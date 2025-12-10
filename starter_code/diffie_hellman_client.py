#!/usr/bin/env python3
import socket
import argparse
import random
from typing import Tuple


def send_common_info(sock: socket.socket, server_address: str, server_port: int) -> Tuple[int, int]:
    """Connect to the server and send base and prime modulus.

    Uses fixed small parameters (g=5, p=23) suitable for this assignment.
    Sends a single line of the form "<base> <prime>\n".
    """
    # Connect to the server
    sock.connect((server_address, server_port))

    # Define base and modulus (prime)
    base = 5
    modulus = 23

    # Send base and modulus to server
    sock.sendall(f"{base} {modulus}\n".encode())

    return base, modulus


# Do NOT modify this function signature, it will be used by the autograder
def dh_exchange_client(server_address: str, server_port: int) -> Tuple[int, int, int, int]:
    """Run a Diffie-Hellman key exchange as the client.

    - Connects to (server_address, server_port)
    - Sends base and modulus to the server
    - Receives the server's public value
    - Sends the client's public value
    - Computes the shared secret

    Returns (base, modulus, private_key, shared_secret).
    """
    # Create a TCP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Send the proposed base and modulus number to the server
        base, modulus = send_common_info(sock, server_address, server_port)

        # Come up with a random private (secret) key in the valid range
        private_key = random.randint(2, modulus - 2)

        # First, receive the server's public value
        data = b""
        while not data.endswith(b"\n"):
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
        server_public_str = data.decode().strip()
        server_public = int(server_public_str)

        # Calculate the shared secret using the client's private key
        shared_secret = pow(server_public, private_key, modulus)

        # Now compute and send the client's public value so the server can
        # also calculate the shared secret
        client_public = pow(base, private_key, modulus)
        sock.sendall(f"{client_public}\n".encode())

        return base, modulus, private_key, shared_secret

    finally:
        sock.close()


def main(args):
    # Optional seed so behavior can be deterministic if needed
    if hasattr(args, "seed") and args.seed is not None:
        random.seed(args.seed)

    base, modulus, secret, shared = dh_exchange_client(args.address, args.port)

    print("Base proposal successful.")
    print("Base int is", base)
    print("Modulus is", modulus)
    print("Secret is", secret)
    print("Shared secret is", shared)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-a",
        "--address",
        default="127.0.0.1",
        help="The address of the server to connect to.",
    )
    parser.add_argument(
        "-p",
        "--port",
        default=8000,
        type=int,
        help="The port of the server to connect to.",
    )
    parser.add_argument(
        "--seed",
        dest="seed",
        type=int,
        help="Random seed to make the exchange deterministic.",
    )
    arguments = parser.parse_args()
    main(arguments)
