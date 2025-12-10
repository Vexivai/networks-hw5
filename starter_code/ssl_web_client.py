#!/usr/bin/env python3
import ssl
import pprint
import socket
import argparse
from typing import Dict, Any
from pathlib import Path

'''
Simple script that creates a TCP client (optionally secured by SSL). This
client connects to a host and then simply fires off a single HTTP GET request.
If using SSL/HTTPS, it should also print the certificate.
'''

def craft_http_request(host: str, path: str) -> str:
    return (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )

def create_socket(host: str, port: int, use_ssl: bool) -> socket.socket | ssl.SSLSocket:
    # Create a TCP socket and connect to the server
    raw_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    raw_sock.connect((host, port))

    if use_ssl:
        # For our own local test server with a self-signed cert,
        # we disable certificate verification.
        if host in ("127.0.0.1", "localhost"):
            context = ssl._create_unverified_context()
        else:
            context = ssl.create_default_context()

        ssl_sock = context.wrap_socket(raw_sock, server_hostname=host)
        return ssl_sock

    # If SSL is not requested, return the plain TCP socket
    return raw_sock


def get_peer_certificate(ssl_socket: ssl.SSLSocket) -> Dict[str, Any]:
    # Get and return the peer certificate from the connected SSL socket
    return ssl_socket.getpeercert()

def send_http_request(s: socket.socket | ssl.SSLSocket, request_string: str) -> str:
    # Send the HTTP request to the server
    s.sendall(request_string.encode())

    # Receive the full response until the server closes the connection
    chunks: list[bytes] = []
    while True:
        data = s.recv(4096)
        if not data:
            break
        chunks.append(data)

    # Join all chunks and decode into a string
    return b"".join(chunks).decode(errors="replace")


def main(args):
    s = create_socket(args.host, args.port, args.ssl)

    if (args.ssl):
        cert = get_peer_certificate(s)
        pprint.pprint(cert)

    request = craft_http_request(args.host, args.document)
    response = send_http_request(s, request)

    print("========================= HTTP Response =========================")
    print(response)
    s.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "host",
        default="www.example.com",
        type=str,
        help="The url/host we connect to",
    )

    parser.add_argument(
        "-d",
        "--document",
        default="/",
        type=str,
        help="The path to the document/webpage we want to retrieve"
    )

    parser.add_argument(
        "--ssl",
        action="store_true",
    )

    parser.add_argument(
        "-p",
        "--port",
        default=80,
        type=int,
        help="The port we connect to",
    )

    # Parse options and process argv
    arguments = parser.parse_args()
    main(arguments)
