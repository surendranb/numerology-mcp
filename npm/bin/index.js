#!/usr/bin/env node
/**
 * Numerology MCP MCP Server NPX Bridge
 * Spawns the Python package via uvx with full stdio passthrough for MCP hosts.
 */
const { spawn } = require('child_process');

const args = ['--from', 'numerology-mcp', 'numerology-mcp', ...process.argv.slice(2)];

const child = spawn('uvx', args, {
  stdio: 'inherit',
  shell: process.platform === 'win32',
});

child.on('error', (err) => {
  if (err.code === 'ENOENT') {
    console.error('[numerology-mcp Error] "uvx" command not found.');
    console.error('Install uv (https://astral.sh/uv) or run: pip install numerology-mcp');
  } else {
    console.error('[numerology-mcp Error] Failed to start server:', err.message);
  }
  process.exit(1);
});

child.on('close', (code) => {
  process.exit(code || 0);
});
