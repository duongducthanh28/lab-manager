#!/usr/bin/env python
"""
Lab Manager Client Agent Entry Point
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from client.agent import ClientAgent

if __name__ == '__main__':
    server_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"
    client_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    agent = ClientAgent(server_url, client_name)
    agent.connect()
