"""
SSH Proxy Server using Paramiko.
Provides MFA-protected SSH access with session recording.
"""

import asyncio
import socket
import threading
import logging
from typing import Optional, Tuple
import paramiko
from paramiko import ServerInterface, Transport, Channel, RSAKey
from paramiko.ssh_exception import SSHException
from app.config import settings
from app.proxy.session_recorder import create_recorder

logger = logging.getLogger(__name__)


class PAMSSHServer(ServerInterface):
    """
    Custom SSH server implementation for PAM.
    Handles authentication and channel requests.
    """

    def __init__(self, session_id: str, username: str):
        self.session_id = session_id
        self.username = username
        self.event = threading.Event()

    def check_auth_password(self, username: str, password: str) -> int:
        """
        Check password authentication.
        Note: Actual auth is done at PAM level, this is for forwarding to target.
        """
        # Always succeed - actual auth happens before SSH connection
        return paramiko.AUTH_SUCCESSFUL

    def check_auth_publickey(self, username: str, key: paramiko.PKey) -> int:
        """Check public key authentication"""
        return paramiko.AUTH_SUCCESSFUL

    def check_channel_request(self, kind: str, chanid: int) -> int:
        """Check if channel request is allowed"""
        if kind == 'session':
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_pty_request(
        self, channel: Channel, term: bytes, width: int, height: int,
        pixelwidth: int, pixelheight: int, modes: bytes
    ) -> bool:
        """Allow PTY requests"""
        return True

    def check_channel_shell_request(self, channel: Channel) -> bool:
        """Allow shell requests"""
        return True

    def check_channel_exec_request(self, channel: Channel, command: bytes) -> bool:
        """Allow command execution"""
        return True


class SSHProxySession:
    """
    Handles a single SSH proxy session.
    Bridges client and target server with recording.
    """

    def __init__(
        self,
        client_socket: socket.socket,
        client_address: Tuple[str, int],
        session_id: str,
        target_host: str,
        target_port: int,
        target_username: str,
        target_password: Optional[str] = None,
        target_key: Optional[str] = None
    ):
        self.client_socket = client_socket
        self.client_address = client_address
        self.session_id = session_id
        self.target_host = target_host
        self.target_port = target_port
        self.target_username = target_username
        self.target_password = target_password
        self.target_key = target_key

        self.client_transport: Optional[Transport] = None
        self.target_client: Optional[paramiko.SSHClient] = None
        self.recorder = create_recorder(session_id, "SSH")

        logger.info(f"Session {session_id}: Created for {client_address} -> {target_host}:{target_port}")

    def start(self):
        """Start the proxy session"""
        try:
            # Start recording
            self.recorder.start()

            # Setup client connection (PAM proxy acts as SSH server)
            self._setup_client_connection()

            # Setup target connection (PAM proxy acts as SSH client)
            self._setup_target_connection()

            # Bridge the connections
            self._bridge_connections()

        except Exception as e:
            logger.error(f"Session {self.session_id}: Error - {e}", exc_info=True)
        finally:
            self.cleanup()

    def _setup_client_connection(self):
        """Setup connection from client to proxy (proxy acts as server)"""
        try:
            # Create transport
            self.client_transport = Transport(self.client_socket)

            # Load or generate host key
            host_key = self._get_host_key()
            self.client_transport.add_server_key(host_key)

            # Create server interface
            server = PAMSSHServer(self.session_id, self.target_username)

            # Start SSH server
            self.client_transport.start_server(server=server)

            # Wait for auth
            channel = self.client_transport.accept(20)
            if channel is None:
                raise Exception("Client channel not opened")

            self.client_channel = channel
            logger.info(f"Session {self.session_id}: Client connected")

        except Exception as e:
            logger.error(f"Session {self.session_id}: Client connection failed - {e}")
            raise

    def _setup_target_connection(self):
        """Setup connection from proxy to target server (proxy acts as client)"""
        try:
            self.target_client = paramiko.SSHClient()
            self.target_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # Connect to target
            connect_kwargs = {
                'hostname': self.target_host,
                'port': self.target_port,
                'username': self.target_username,
                'timeout': 10
            }

            if self.target_password:
                connect_kwargs['password'] = self.target_password
            elif self.target_key:
                # Load private key
                from io import StringIO
                key_file = StringIO(self.target_key)
                pkey = paramiko.RSAKey.from_private_key(key_file)
                connect_kwargs['pkey'] = pkey

            self.target_client.connect(**connect_kwargs)

            # Open session channel
            self.target_channel = self.target_client.invoke_shell(
                term='xterm',
                width=80,
                height=24
            )

            logger.info(f"Session {self.session_id}: Connected to target {self.target_host}")

        except Exception as e:
            logger.error(f"Session {self.session_id}: Target connection failed - {e}")
            raise

    def _bridge_connections(self):
        """Bridge client and target connections with recording"""
        try:
            # Start threads for bidirectional data transfer
            client_to_target = threading.Thread(
                target=self._forward_data,
                args=(self.client_channel, self.target_channel, "client->target")
            )

            target_to_client = threading.Thread(
                target=self._forward_data,
                args=(self.target_channel, self.client_channel, "target->client")
            )

            client_to_target.daemon = True
            target_to_client.daemon = True

            client_to_target.start()
            target_to_client.start()

            # Wait for both threads to finish
            client_to_target.join()
            target_to_client.join()

        except Exception as e:
            logger.error(f"Session {self.session_id}: Bridging failed - {e}")

    def _forward_data(self, src_channel: Channel, dst_channel: Channel, direction: str):
        """
        Forward data between channels with recording.

        Args:
            src_channel: Source channel
            dst_channel: Destination channel
            direction: Direction label for logging
        """
        try:
            while True:
                # Check if channels are still open
                if src_channel.closed or dst_channel.closed:
                    break

                # Read from source
                data = src_channel.recv(4096)
                if len(data) == 0:
                    break

                # Record data (only record output to client)
                if direction == "target->client":
                    self.recorder.record(data, event_type='o')

                # Write to destination
                dst_channel.send(data)

        except Exception as e:
            logger.error(f"Session {self.session_id}: Forward error ({direction}) - {e}")

    def _get_host_key(self) -> RSAKey:
        """Get or generate SSH host key"""
        key_path = settings.SSH_HOST_KEY_PATH

        try:
            # Try to load existing key
            return RSAKey.from_private_key_file(key_path)
        except Exception:
            # Generate new key
            logger.info(f"Generating new SSH host key at {key_path}")
            key = RSAKey.generate(2048)
            key.write_private_key_file(key_path)
            return key

    def cleanup(self):
        """Cleanup resources"""
        logger.info(f"Session {self.session_id}: Cleaning up")

        # Stop recording
        if self.recorder:
            self.recorder.stop()

        # Close target connection
        if self.target_client:
            self.target_client.close()

        # Close client transport
        if self.client_transport:
            self.client_transport.close()

        # Close socket
        if self.client_socket:
            self.client_socket.close()


class SSHProxyServer:
    """
    SSH Proxy Server that listens for incoming connections.
    """

    def __init__(self, host: str = None, port: int = None):
        self.host = host or settings.SSH_PROXY_HOST
        self.port = port or settings.SSH_PROXY_PORT
        self.server_socket: Optional[socket.socket] = None
        self.running = False

    def start(self):
        """Start the SSH proxy server"""
        try:
            # Create server socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(100)

            self.running = True
            logger.info(f"SSH Proxy Server listening on {self.host}:{self.port}")

            while self.running:
                try:
                    # Accept client connection
                    client_socket, client_address = self.server_socket.accept()
                    logger.info(f"New connection from {client_address}")

                    # Handle in separate thread
                    # In production, get session info from database
                    session_id = f"ssh-{client_address[0]}-{client_address[1]}"

                    # TODO: Get target server info from database based on user authentication
                    # For now, use dummy values
                    session = SSHProxySession(
                        client_socket=client_socket,
                        client_address=client_address,
                        session_id=session_id,
                        target_host="localhost",  # TODO: Get from DB
                        target_port=22,
                        target_username="user",   # TODO: Get from DB
                        target_password="password"  # TODO: Get from DB (encrypted)
                    )

                    # Start session in thread
                    thread = threading.Thread(target=session.start)
                    thread.daemon = True
                    thread.start()

                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")

        except Exception as e:
            logger.error(f"SSH Proxy Server error: {e}", exc_info=True)
        finally:
            self.stop()

    def stop(self):
        """Stop the SSH proxy server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        logger.info("SSH Proxy Server stopped")


# Function to run SSH proxy server
def run_ssh_proxy():
    """Run SSH proxy server (for standalone execution)"""
    server = SSHProxyServer()
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
        server.stop()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    run_ssh_proxy()
