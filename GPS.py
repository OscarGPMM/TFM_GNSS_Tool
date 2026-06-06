import socket

# Realiza las conexiones seriales en el main.py

class GPS:
    def readline(self):
        raise Exception("Not implemmented")
    def close(self):
        raise Exception("Not implemmented")
    
class SerialGPS(GPS):

    def __init__(self, ser):
        self.serial = ser

    def readline(self):
        line = self.serial.readline()
        return line.decode('utf-8', errors='replace')
    
    def close(self):
        self.serial.close()

class TCP_GPS(GPS):

    _buffer = b""

    def __init__(self, s):

        self.s = s
        self.s.settimeout(1)

    def readline(self):

        try:
            while len(self._buffer) < 1024:
                data = self.s.recv(1024)
                self._buffer += data
        except socket.timeout:
            pass

        line_break = b'\r\n'
        next_line = self._buffer.find(line_break)

        line = self._buffer[:next_line].decode()

        self._buffer = self._buffer[next_line+len(line_break):]

        return line
    
    def close(self):
        self.s.close()

class Empty(GPS): 
    def __init__(self) -> None:
        super().__init__()

