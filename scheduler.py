import threading
from datetime import datetime

from database import get_pending, update_status
from messenger import send_message


class MessageScheduler:

    def __init__(self):
        self.stop_event = threading.Event()
        self.busy = threading.Lock()

    def start(self):
        threading.Thread(
            target=self.run,
            daemon=True
        ).start()

    def run(self):
        while not self.stop_event.is_set():

            try:
                now = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                for msg_id, phone, message, media in get_pending(now):

                    if self.stop_event.is_set():
                        break

                    with self.busy:
                        try:
                            update_status(msg_id, "Sending")

                            send_message(phone, message, media)

                            update_status(msg_id, "Dispatched")

                        except Exception as e:
                            print(e)
                            update_status(msg_id, "Failed")

                    self.stop_event.wait(5)

            except Exception as e:
                print("Scheduler error:", e)

            self.stop_event.wait(2)

    def stop(self):
        self.stop_event.set()