"""Show in a web browser what the face node sees."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading


class Viewer:
    """Serve the newest picture as live video at http://<the Jetson's address>:<port>."""

    def __init__(self, port: int) -> None:
        self.jpeg = b''
        self.new_picture = threading.Condition()
        viewer = self

        class Page(BaseHTTPRequestHandler):
            """Send each new picture to the browser, which shows them as video."""

            def do_GET(self) -> None:
                self.send_response(200)
                self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
                self.end_headers()
                try:
                    while True:
                        with viewer.new_picture:
                            viewer.new_picture.wait()
                            jpeg = viewer.jpeg
                        self.wfile.write(
                            b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpeg + b'\r\n')
                except (BrokenPipeError, ConnectionResetError):
                    pass  # the browser tab was closed

            def log_message(self, *args: object) -> None:
                pass  # keep the terminal quiet

        server = ThreadingHTTPServer(('', port), Page)
        threading.Thread(target=server.serve_forever, daemon=True).start()

    def show(self, jpeg: bytes) -> None:
        """Hand over a new picture for the browsers that are watching."""
        with self.new_picture:
            self.jpeg = jpeg
            self.new_picture.notify_all()
