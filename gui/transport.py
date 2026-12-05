import socket

from abc import ABC, abstractmethod

class TransportIf(ABC):
    @abstractmethod
    def send(self, data: bytes):
        pass 

    @abstractmethod
    def receive(self):
        pass

    @abstractmethod
    def close(self):
        pass

class TransportUDP(TransportIf):

    def __init__(self, tx_ip, rx_ip, udp_port):
        self.tx_ip = tx_ip
        self.rx_ip = rx_ip
        self.udp_port = udp_port

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((self.rx_ip, self.udp_port))
        self.sock.setblocking(False)

    def send(self, data: bytes):
        self.sock.sendto(data, (self.tx_ip, self.udp_port))

    def receive(self):
        try:
            raw_data, addr = self.sock.recvfrom(4096)
            return raw_data
        except BlockingIOError:
            return None

    def close(self):
        self.sock.close()

        
