import csv
import sys
from datetime import datetime
import serial
import serial.tools.list_ports


def select_port():
    """Scans and lists available COM/USB serial ports for the user to choose."""
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No serial devices found. Connect a device and try again.")
        sys.exit(1)

    print("\nAvailable Serial ports:")
    for index, port in enumerate(ports):
        print(f"[{index}] {port.device} - {port.description}")

    while True:
        try:
            choice = int(input("\nSelect port number: "))
            if 0 <= choice < len(ports):
                return ports[choice].device
            print("Invalid number. Try again.")
        except ValueError:
            print("Please enter a valid number.")


def start_logging(port, baud_rate=115200):
    """Reads live serial data with timestamps."""
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"serial_log_{timestamp_str}.csv"
    ser = None

    try:
        ser = serial.Serial(port, baud_rate, timeout=1)
        print(f"\nConnected to {port} at {baud_rate} baud.")
        print(f"Logging data to '{filename}'. Press Ctrl+C to stop.\n")

        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Timestamp", "Data"])

            while True:
                if ser.in_waiting > 0:
                    raw_line = ser.readline().decode("utf-8", errors="replace").strip()
                    if raw_line:
                        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                        print(f"[{current_time}] {raw_line}")
                        writer.writerow([current_time, raw_line])
                        file.flush()

    except serial.SerialException as e:
        print(f"\nSerial connection error: {e}")
    except KeyboardInterrupt:
        print(f"\n\nLogging stopped by user. File saved as '{filename}'.")
    finally:
        if ser is not None and ser.is_open:
            ser.close()


if __name__ == "__main__":
    selected_port = select_port()
    baud_input = input("Enter baud rate (press Enter for default 115200): ").strip()
    baud = int(baud_input) if baud_input.isdigit() else 115200
    start_logging(selected_port, baud)
