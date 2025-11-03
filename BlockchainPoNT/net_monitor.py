import psutil
import time
import subprocess
import threading

# Global storage for the last known packet count and bytes
# Protected by a lock for thread-safe access
LAST_ADAPTER_STATS = {}
STATS_LOCK = threading.Lock()

def get_network_interfaces():
    """Returns a list of all available network adapter names."""
    try:
        # Get interface stats where the adapter is up
        return [
            iface for iface, stats in psutil.net_if_stats().items() 
            if stats.isup
        ]
    except Exception:
        return ["eth0", "wlan0", "lo"] # Fallback list

def list_usb_devices():
    """Simulates lsusb or similar command to list external devices."""
    try:
        # This works best on Linux/macOS. Windows users may see an error.
        result = subprocess.run(['lsusb'], capture_output=True, text=True, check=True)
        return result.stdout.strip().split('\n')
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ["(lsusb not available or failed)", "Device: Better Network Adapter", "Device: External USB Wi-Fi"]

def get_traffic_proof_delta(adapters):
    """
    Calculates the new total packets and bytes (I/O, O/I) across selected adapters 
    since the last time this function was called. This is the PoNT "work."
    """
    with STATS_LOCK:
        current_io = psutil.net_io_counters(pernic=True)
        
        total_new_packets = 0
        total_new_bytes = 0
        
        for adapter in adapters:
            if adapter in current_io:
                current_data = current_io[adapter]
                current_packets = current_data.packets_sent + current_data.packets_recv
                current_bytes = current_data.bytes_sent + current_data.bytes_recv
                
                # Check against the last recorded stats
                if adapter in LAST_ADAPTER_STATS:
                    new_packets = current_packets - LAST_ADAPTER_STATS[adapter]['packets']
                    new_bytes = current_bytes - LAST_ADAPTER_STATS[adapter]['bytes']
                    
                    # Accumulate for the entire proof interval
                    total_new_packets += max(0, new_packets)
                    total_new_bytes += max(0, new_bytes)
                
                # Update the global last count for the next delta calculation
                LAST_ADAPTER_STATS[adapter] = {
                    'packets': current_packets, 
                    'bytes': current_bytes
                }

        # Return the accumulated "Proof" for this interval
        return {
            "packets": total_new_packets,
            "bytes": total_new_bytes
        }