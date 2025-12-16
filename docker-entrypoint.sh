#!/bin/bash
# Docker entrypoint script to fix permissions for mounted volumes
# This ensures HwHiAiUser (UID 1000) can write to mounted directories

set -e

# Fix permissions for mounted volumes
# Only change ownership if we're running as root (during initialization)
if [ "$(id -u)" = "0" ]; then
    echo "=========================================="
    echo "Fixing permissions for mounted volumes..."
    echo "=========================================="
    
    # Ensure directories exist (create if they don't)
    mkdir -p /app/storage /app/logs /app/results
    mkdir -p /app/storage/chroma
    
    # Fix ownership for storage directory
    echo "Fixing /app/storage permissions..."
    chown -R HwHiAiUser:HwHiAiUser /app/storage || {
        echo "Warning: Failed to chown /app/storage, trying with force..."
        chown -Rf HwHiAiUser:HwHiAiUser /app/storage || true
    }
    chmod -R 775 /app/storage || {
        echo "Warning: Failed to chmod /app/storage"
    }
    
    # Fix ownership for logs directory
    echo "Fixing /app/logs permissions..."
    chown -R HwHiAiUser:HwHiAiUser /app/logs || {
        echo "Warning: Failed to chown /app/logs, trying with force..."
        chown -Rf HwHiAiUser:HwHiAiUser /app/logs || true
    }
    chmod -R 775 /app/logs || {
        echo "Warning: Failed to chmod /app/logs"
    }
    
    # Fix ownership for results directory
    echo "Fixing /app/results permissions..."
    chown -R HwHiAiUser:HwHiAiUser /app/results || {
        echo "Warning: Failed to chown /app/results, trying with force..."
        chown -Rf HwHiAiUser:HwHiAiUser /app/results || true
    }
    chmod -R 775 /app/results || {
        echo "Warning: Failed to chmod /app/results"
    }
    
    # Also fix ownership for config.yaml if it exists
    if [ -f "/app/config.yaml" ]; then
        chown HwHiAiUser:HwHiAiUser /app/config.yaml 2>/dev/null || true
    fi
    
    # Verify permissions
    echo "Verifying permissions..."
    ls -la /app/ | grep -E "(storage|logs|results)" || true
    
    # Test write permission
    echo "Testing write permissions..."
    if touch /app/logs/.permission_test 2>/dev/null; then
        rm -f /app/logs/.permission_test
        echo "✓ Write permission test passed"
    else
        echo "✗ Write permission test failed - this may cause issues"
    fi
    
    echo "=========================================="
    echo "Switching to HwHiAiUser and starting application..."
    echo "=========================================="
    
    # Switch to HwHiAiUser and execute the command
    exec gosu HwHiAiUser "$@"
else
    # Already running as HwHiAiUser, execute directly
    echo "Already running as HwHiAiUser (UID: $(id -u)), executing command directly..."
    exec "$@"
fi

