"""
Generic BM25 retrieval node using LangChain's BM25Retriever.

Performs BM25 scoring on a corpus of documents using langchain_community.retrievers.
All business logic (document preparation, result formatting) should be handled by components.
"""

from __future__ import annotations

from typing import List, Sequence

from langchain.schema import Document
from langchain_community.retrievers import BM25Retriever

from ..core.context import ExecutionContext
from ..core.node import Node
from ..utils.logging import get_logger

logger = get_logger(__name__)


def _has_cjk(text: str) -> bool:
    """Return True if text contains any CJK (Chinese) characters."""
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def _has_latin(text: str) -> bool:
    """Return True if text contains any basic Latin letters (A-Z/a-z)."""
    return any(("A" <= ch <= "Z") or ("a" <= ch <= "z") for ch in text)


def _count_cjk_chars(text: str) -> int:
    """Count the number of CJK (Chinese) characters in text."""
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def _count_latin_chars(text: str) -> int:
    """Count the number of Latin letters (A-Z/a-z) in text."""
    return sum(1 for ch in text if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))


def _detect_corpus_language(documents: Sequence[Document | str]) -> str:
    """
    Roughly detect corpus language between 'zh' and 'en'
    based on the first few document contents.
    When both languages are present, choose the one with more characters.
    """
    sample_texts: List[str] = []
    for item in documents[:5]:
        if isinstance(item, Document):
            sample_texts.append(item.page_content or "")
        else:
            sample_texts.append(str(item))
    sample = " ".join(sample_texts)

    has_cjk = _has_cjk(sample)
    has_latin = _has_latin(sample)

    if has_cjk and not has_latin:
        return "zh"
    if has_latin and not has_cjk:
        return "en"
    
    # Mixed: count characters and choose the language with more characters
    if has_cjk and has_latin:
        cjk_count = _count_cjk_chars(sample)
        latin_count = _count_latin_chars(sample)
        logger.debug(
            f"Mixed language detected: CJK={cjk_count}, Latin={latin_count}, "
            f"choosing {'zh' if cjk_count >= latin_count else 'en'}"
        )
        return "zh" if cjk_count >= latin_count else "en"
    
    # Unknown: default to English
    return "en"


class BM25RetrieverNode(Node):
    """
    Generic BM25 retrieval node using LangChain's BM25Retriever.

    Expects the payload to provide:
    - `bm25_documents`: List of Document objects or texts to search
    - `parameter_keywords`: List of keywords for BM25 retrieval (preferred)
    - `query`: Search query string (fallback if parameter_keywords not available)
    - `bm25_top_k`: Number of results to return (default: from constructor)

    Stores results in:
    - `{result_key}`: List of Document objects with relevance scores
    """

    def __init__(
        self,
        result_key: str = "bm25_results",
        top_k: int = 5,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.result_key = result_key
        self.top_k = top_k

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Execute BM25 retrieval using LangChain's BM25Retriever."""
        payload = context.payload

        documents: Sequence[Document | str] = payload.get("bm25_documents", [])
        if not documents:
            raise ValueError(
                "`bm25_documents` is required. Expected a list of Document objects or texts."
            )

        # BM25 retrieval uses keywords instead of query
        parameter_keywords: Sequence[str] = payload.get("parameter_keywords", [])
        selected_keywords: List[str] = []
        
        if parameter_keywords:
            # Detect corpus language (Chinese vs. English) from documents
            corpus_lang = _detect_corpus_language(documents)

            # Select keywords whose language matches the corpus language
            if corpus_lang == "zh":
                selected_keywords = [
                    kw for kw in parameter_keywords if _has_cjk(str(kw))
                ]
            else:
                selected_keywords = [
                    kw
                    for kw in parameter_keywords
                    if _has_latin(str(kw)) and not _has_cjk(str(kw))
                ]

            # Fallback: if filtering removed everything, use all keywords
            if not selected_keywords:
                selected_keywords = list(parameter_keywords)

            # Use language-consistent keywords for BM25 retrieval
            search_text = " ".join(selected_keywords)
            logger.debug(
                "BM25 retrieval using %d/%d %s keywords: %s...",
                len(selected_keywords),
                len(parameter_keywords),
                corpus_lang,
                search_text[:100],
            )
        else:
            # Fallback to query if keywords not available
            query: str | None = payload.get("query")
            if not query:
                raise ValueError(
                    "Either `parameter_keywords` or `query` is required for BM25 retrieval."
                )
            search_text = query
            logger.debug(f"BM25 retrieval using query (fallback): {search_text[:100]}...")

        top_k = payload.get("bm25_top_k", self.top_k)

        # Convert to Document objects if needed
        doc_list: List[Document] = []
        for item in documents:
            if isinstance(item, Document):
                doc_list.append(item)
            else:
                doc_list.append(Document(page_content=str(item)))

        # Create BM25 retriever from documents with top_k setting
        retriever = BM25Retriever.from_documents(doc_list, k=top_k)

        # Perform retrieval using keywords (or query as fallback)
        results = retriever.invoke(search_text)

        # Post-processing: verify results contain at least one keyword
        # This prevents BM25 from returning irrelevant results due to sensitivity issues
        if parameter_keywords and results:
            # Use selected_keywords if available, otherwise use all parameter_keywords
            keywords_to_check = selected_keywords if selected_keywords else list(parameter_keywords)
            
            def _contains_any_keyword(doc: Document, keywords: Sequence[str]) -> bool:
                """Check if document content contains any of the keywords."""
                content = doc.page_content.lower() if doc.page_content else ""
                return any(kw.lower() in content for kw in keywords if kw)
            
            # Check if any result contains at least one keyword
            has_keyword_match = any(
                _contains_any_keyword(doc, keywords_to_check) for doc in results
            )
            
            if not has_keyword_match:
                logger.warning(
                    f"BM25 results don't contain any keywords, trying individual keyword retrieval..."
                )
                # Try each keyword individually until we find a match
                found_results = None
                last_results = results  # Keep original results as fallback
                
                # First, try keywords in the same language as corpus
                for keyword in keywords_to_check:
                    if not keyword:
                        continue
                    keyword_results = retriever.invoke(keyword)
                    if keyword_results:
                        # Check if this keyword's results contain the keyword
                        if any(_contains_any_keyword(doc, [keyword]) for doc in keyword_results):
                            found_results = keyword_results
                            logger.debug(
                                f"Found matching results for keyword '{keyword}': {len(keyword_results)} results"
                            )
                            break
                        last_results = keyword_results  # Update last results
                
                # If no match found with same-language keywords, try alternative language keywords
                if not found_results and parameter_keywords:
                    # Get alternative language keywords
                    corpus_lang = _detect_corpus_language(documents)
                    if corpus_lang == "zh":
                        # Try English keywords
                        alt_keywords = [
                            kw
                            for kw in parameter_keywords
                            if _has_latin(str(kw)) and not _has_cjk(str(kw))
                        ]
                    else:
                        # Try Chinese keywords
                        alt_keywords = [
                            kw for kw in parameter_keywords if _has_cjk(str(kw))
                        ]
                    
                    if alt_keywords:
                        logger.debug(
                            f"No match with {corpus_lang} keywords, trying {len(alt_keywords)} alternative language keywords..."
                        )
                        for keyword in alt_keywords:
                            if not keyword:
                                continue
                            keyword_results = retriever.invoke(keyword)
                            if keyword_results:
                                # Check if this keyword's results contain the keyword
                                if any(_contains_any_keyword(doc, [keyword]) for doc in keyword_results):
                                    found_results = keyword_results
                                    logger.debug(
                                        f"Found matching results for alternative language keyword '{keyword}': {len(keyword_results)} results"
                                    )
                                    break
                                last_results = keyword_results  # Update last results
                
                # Use found results, or fallback to last individual keyword search, or original results
                if found_results:
                    results = found_results
                else:
                    results = last_results
                    logger.warning(
                        f"No keyword matches found in individual searches (both languages), using last retrieval results"
                    )

        logger.debug(f"BM25 retrieval returned {len(results)} results for search: {search_text[:50]}...")

        return context.update(**{self.result_key: results})
