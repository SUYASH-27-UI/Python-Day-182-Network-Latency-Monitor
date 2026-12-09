
import subprocess
import platform
import csv
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

HOSTS = [
    "google.com",
    "github.com",
    "python.org",
    "cloudflare.com"
]

def check_host(host):
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1", "-w", "2000", host]
    else:
        command = ["ping", "-c", "1", "-W", "2", host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5
        )

        output = result.stdout

        if result.returncode == 0:
            latency = "N/A"

            for part in output.split():
                if "time=" in part.lower():
                    latency = part.split("=")[-1]
                    break

            return [host, "ONLINE", latency]

        return [host, "OFFLINE", "N/A"]

    except (subprocess.TimeoutExpired, OSError):
        return [host, "ERROR", "N/A"]


def main():
    results = []

    print("\n===== NETWORK MONITOR =====")
    print("Checking servers...\n")

    with ThreadPoolExecutor(max_workers=4) as executor:
        tasks = [
            executor.submit(check_host, host)
            for host in HOSTS
        ]

        for task in as_completed(tasks):
            result = task.result()
            results.append(result)

            print(
                f"{result[0]} | "
                f"{result[1]} | "
                f"Latency: {result[2]}"
            )

    with open("network_report.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Timestamp",
            "Host",
            "Status",
            "Latency"
        ])

        for host, status, latency in results:
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                host,
                status,
                latency
            ])

    print("\nReport saved: network_report.csv")


if __name__ == "__main__":
    main()
