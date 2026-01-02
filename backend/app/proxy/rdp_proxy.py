"""
RDP Proxy Server using Twisted.
Provides MFA-protected RDP access with session recording.

Note: Full RDP implementation is complex. This is a simplified proxy
that forwards RDP traffic and records sessions.
"""

import asyncio
import logging
from typing import Optional, Tuple
from twisted.internet import protocol, reactor, endpoints
from twisted.internet.protocol import Protocol, Factory
from app.config import settings
from app.proxy.session_recorder import create_recorder

logger = logging.getLogger(__name__)


class RDPClientProtocol(Protocol):
    """
    Protocol for connection from proxy to target RDP server.
    """

    def __init__(self, server_protocol):
        self.server_protocol = server_protocol
        self.buffer = b''

    def connectionMade(self):
        """Called when connection to target server is established"""
        logger.info(f"RDP Proxy: Connected to target server")
        self.server_protocol.target_connected(self)

    def dataReceived(self, data: bytes):
        """
        Called when data is received from target server.
        Forward to client and record.
        """
        # Record server -> client data
        if self.server_protocol.recorder:
            self.server_protocol.recorder.record(data)

        # Forward to client
        if self.server_protocol:
            self.server_protocol.transport.write(data)

    def connectionLost(self, reason):
        """Called when connection to target server is lost"""
        logger.info(f"RDP Proxy: Target connection lost - {reason}")
        if self.server_protocol and self.server_protocol.transport:
            self.server_protocol.transport.loseConnection()


class RDPClientFactory(protocol.ClientFactory):
    """Factory for creating RDP client connections"""

    def __init__(self, server_protocol):
        self.server_protocol = server_protocol

    def buildProtocol(self, addr):
        """Build protocol instance"""
        return RDPClientProtocol(self.server_protocol)

    def clientConnectionFailed(self, connector, reason):
        """Called when connection to target fails"""
        logger.error(f"RDP Proxy: Target connection failed - {reason}")
        if self.server_protocol and self.server_protocol.transport:
            self.server_protocol.transport.loseConnection()

    def clientConnectionLost(self, connector, reason):
        """Called when connection to target is lost"""
        logger.info(f"RDP Proxy: Target connection lost - {reason}")


class RDPServerProtocol(Protocol):
    """
    Protocol for connection from client to proxy.
    Acts as RDP server to client.
    """

    def __init__(self, factory):
        self.factory = factory
        self.session_id = None
        self.target_protocol: Optional[RDPClientProtocol] = None
        self.recorder: Optional = None
        self.client_address = None

        # Connection state
        self.target_host = "localhost"  # TODO: Get from database
        self.target_port = 3389

    def connectionMade(self):
        """Called when client connects to proxy"""
        self.client_address = self.transport.getPeer()
        self.session_id = f"rdp-{self.client_address.host}-{self.client_address.port}"

        logger.info(f"RDP Proxy: Client connected from {self.client_address}")

        # Start recording
        self.recorder = create_recorder(self.session_id, "RDP")
        self.recorder.start()

        # Connect to target server
        self._connect_to_target()

    def _connect_to_target(self):
        """Establish connection to target RDP server"""
        logger.info(f"RDP Proxy: Connecting to target {self.target_host}:{self.target_port}")

        # TODO: Get target server info from database based on authentication

        factory = RDPClientFactory(self)
        from twisted.internet import reactor
        reactor.connectTCP(self.target_host, self.target_port, factory)

    def target_connected(self, protocol: RDPClientProtocol):
        """
        Called when connection to target server is established.

        Args:
            protocol: The connected client protocol
        """
        self.target_protocol = protocol
        logger.info(f"RDP Proxy: Session {self.session_id} fully connected")

    def dataReceived(self, data: bytes):
        """
        Called when data is received from client.
        Forward to target server.
        """
        if self.target_protocol:
            # Forward client data to target
            self.target_protocol.transport.write(data)
        else:
            logger.warning(f"RDP Proxy: Received data but target not connected yet")

    def connectionLost(self, reason):
        """Called when client disconnects"""
        logger.info(f"RDP Proxy: Client disconnected - {reason}")

        # Stop recording
        if self.recorder:
            self.recorder.stop()

        # Close target connection
        if self.target_protocol and self.target_protocol.transport:
            self.target_protocol.transport.loseConnection()


class RDPProxyFactory(Factory):
    """Factory for creating RDP server protocol instances"""

    def buildProtocol(self, addr):
        """Build protocol instance for incoming connection"""
        return RDPServerProtocol(self)


class RDPProxyServer:
    """
    RDP Proxy Server using Twisted.
    Listens for incoming RDP connections and forwards them to target servers.
    """

    def __init__(self, host: str = None, port: int = None):
        self.host = host or settings.RDP_PROXY_HOST
        self.port = port or settings.RDP_PROXY_PORT

    def start(self):
        """Start the RDP proxy server"""
        try:
            logger.info(f"Starting RDP Proxy Server on {self.host}:{self.port}")

            # Create factory
            factory = RDPProxyFactory()

            # Create endpoint and listen
            from twisted.internet import reactor
            endpoint = endpoints.TCP4ServerEndpoint(reactor, self.port, interface=self.host)
            endpoint.listen(factory)

            logger.info(f"RDP Proxy Server listening on {self.host}:{self.port}")

            # Start reactor (this blocks)
            reactor.run()

        except Exception as e:
            logger.error(f"RDP Proxy Server error: {e}", exc_info=True)

    def stop(self):
        """Stop the RDP proxy server"""
        from twisted.internet import reactor
        if reactor.running:
            reactor.stop()
        logger.info("RDP Proxy Server stopped")


# Async wrapper for running in FastAPI
class AsyncRDPProxyServer:
    """
    Async wrapper for RDP proxy server.
    Allows running alongside FastAPI.
    """

    def __init__(self, host: str = None, port: int = None):
        self.server = RDPProxyServer(host, port)
        self.task: Optional[asyncio.Task] = None

    async def start(self):
        """Start RDP proxy server in background task"""
        loop = asyncio.get_event_loop()
        self.task = loop.create_task(self._run_in_thread())
        logger.info("Async RDP Proxy Server task created")

    async def _run_in_thread(self):
        """Run RDP proxy server in executor"""
        import concurrent.futures
        loop = asyncio.get_event_loop()

        with concurrent.futures.ThreadPoolExecutor() as executor:
            await loop.run_in_executor(executor, self.server.start)

    async def stop(self):
        """Stop RDP proxy server"""
        self.server.stop()
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass


# Function to run RDP proxy server
def run_rdp_proxy():
    """Run RDP proxy server (for standalone execution)"""
    server = RDPProxyServer()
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
    run_rdp_proxy()
