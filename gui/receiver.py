import socket
import struct
import protocol
from abc import ABC, abstractmethod

class TransportIf(ABC):
    @abstractmethod
    def send(self, data: bytes, seq):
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

    def send(self, data: bytes, seq):
        packet = protocol.build_packet(protocol.COMMAND, seq, )


    def receive(self):

    def close(self):
        
