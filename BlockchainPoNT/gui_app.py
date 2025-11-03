import customtkinter as ctk
import threading
import time
import net_monitor
from pon_core import ProNetTraChain
import qrcode
import io
import datetime
class ProNetTraGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PoNT Validator: PROOF OF NETWORK TRAFFIC")
        self.geometry("1100x700")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue") # Beautiful coloring
        
        self.chain = ProNetTraChain()
        self.is_monitoring = threading.Event() # For stopping the thread gracefully
        self.current_proof_packets = 0
        self.current_proof_bytes = 0
        self.last_mine_time = time.time()
        self.selected_adapters = []
        
        # --- Configure Layout (Legendary Conquest) ---
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(3, weight=1) # Live Reel takes vertical space

        self._setup_adapter_frame()
        self._setup_stats_frame()
        self._setup_transaction_frame()
        self._setup_live_reel()
        
        # Start periodic GUI update (runs every 500ms in the main thread)
        self.after(500, self._update_gui_stats) 
        
    def _setup_adapter_frame(self):
        # Frame 1: Adapter and Device Selection
        adapter_frame = ctk.CTkFrame(self)
        adapter_frame.grid(row=0, column=0, padx=20, pady=10, sticky="nsew", columnspan=2)
        adapter_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Adapter Multi-Selector (Checkboxes for one or multiple)
        adapter_label = ctk.CTkLabel(adapter_frame, text="Select Adapters (wlan0, eth0, lo):", font=ctk.CTkFont(size=14, weight="bold"))
        adapter_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.adapter_checkboxes = []
        adapters = net_monitor.get_network_interfaces()
        
        for i, adapter in enumerate(adapters[:4]): # Limit to 4 for clean GUI
            var = ctk.StringVar(value=adapter)
            cb = ctk.CTkCheckBox(adapter_frame, text=adapter, variable=var, onvalue=adapter, offvalue="")
            cb.grid(row=i + 1, column=0, padx=10, pady=2, sticky="w")
            self.adapter_checkboxes.append(cb)
            
        # Device Listing (lsusb/psutils)
        device_label = ctk.CTkLabel(adapter_frame, text="Connected Terminal/USB Devices:", font=ctk.CTkFont(size=14, weight="bold"))
        device_label.grid(row=0, column=1, padx=10, pady=5, sticky="w")
        
        device_list = net_monitor.list_usb_devices()
        self.device_listbox = ctk.CTkTextbox(adapter_frame, height=80)
        self.device_listbox.grid(row=1, column=1, rowspan=3, padx=10, pady=5, sticky="nsew")
        self.device_listbox.insert("end", "\n".join(device_list[:5]))
        self.device_listbox.configure(state="disabled")

        # Start/Stop Button
        self.start_button = ctk.CTkButton(adapter_frame, text="START PROOF OF TRAFFIC", command=self.toggle_monitoring, fg_color="green")
        self.start_button.grid(row=4, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

    def _setup_stats_frame(self):
        # Frame 2: Real-time Stats Display
        stats_frame = ctk.CTkFrame(self)
        stats_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        # PoNT Metrics
        self.stats_labels = {
            "block": ctk.CTkLabel(stats_frame, text="Current Block: 0.01", font=ctk.CTkFont(size=14, weight="bold")),
            "packets": ctk.CTkLabel(stats_frame, text="Packets (Interval): 0", font=ctk.CTkFont(size=14)),
            "bytes": ctk.CTkLabel(stats_frame, text="Bytes (Interval): 0 B", font=ctk.CTkFont(size=14)),
            "next_time": ctk.CTkLabel(stats_frame, text="Next Block: 15:00", font=ctk.CTkFont(size=14, weight="bold"), text_color="yellow")
        }
        
        for i, (key, label) in enumerate(self.stats_labels.items()):
            label.grid(row=i, column=0, columnspan=2, padx=10, pady=5, sticky="w")

    def _setup_transaction_frame(self):
        # Frame 3: Transaction and QR Code
        tx_frame = ctk.CTkFrame(self)
        tx_frame.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        tx_frame.grid_columnconfigure(0, weight=1)
        tx_frame.grid_columnconfigure(1, weight=1)

        # Send/Receive Inputs
        self.recipient_entry = ctk.CTkEntry(tx_frame, placeholder_text="Receive/Send Address...")
        self.recipient_entry.grid(row=0, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        self.amount_entry = ctk.CTkEntry(tx_frame, placeholder_text="Amount (ProNetTra)")
        self.amount_entry.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        # Transaction Button
        send_button = ctk.CTkButton(tx_frame, text="Send Transaction", command=self._send_transaction)
        send_button.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        # QR Code Display (Placeholder)
        self.qr_label = ctk.CTkLabel(tx_frame, text="Show QR Code (Receive)", fg_color="gray", corner_radius=5)
        self.qr_label.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        # For simplicity, we'll just update the text with a mock QR code info
        self.qr_label.bind("<Button-1>", self._show_qr_code) 
        
    def _setup_live_reel(self):
        # Frame 4: High-Feed Live Reel
        self.live_reel_label = ctk.CTkLabel(self, text="High Feed Live Reel (Traffic / Blocks / Transactions)", font=ctk.CTkFont(size=14, weight="bold"))
        self.live_reel_label.grid(row=2, column=0, columnspan=2, padx=20, pady=(10, 0), sticky="sw")
        
        self.live_reel = ctk.CTkTextbox(self, height=200)
        self.live_reel.grid(row=3, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="nsew")
        self.live_reel.insert("end", f"[{datetime.time().strftime('%H:%M:%S')}] Awaiting START PROOF OF TRAFFIC...\n")
        self.live_reel.see("end") # Always scroll to bottom

    def toggle_monitoring(self):
        selected = [cb.get() for cb in self.adapter_checkboxes if cb.get()]
        if not selected:
            self.live_reel.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] ERROR: Select at least one adapter!\n")
            self.live_reel.see("end")
            return

        if self.is_monitoring.is_set():
            # Stop monitoring
            self.is_monitoring.clear()
            self.start_button.configure(text="START PROOF OF TRAFFIC", fg_color="green")
            self.live_reel.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] PoNT Monitoring Stopped.\n")
        else:
            # Start monitoring
            self.selected_adapters = selected
            self.is_monitoring.set()
            self.last_mine_time = time.time()
            self.start_button.configure(text="STOP PROOF OF TRAFFIC", fg_color="red")
            self.live_reel.insert("end", f"[{datetime.time().strftime('%H:%M:%S')}] PoNT Monitoring Started on {', '.join(selected)}.\n")

            # Start the miner loop in a daemon thread
            threading.Thread(target=self._pon_mining_loop, daemon=True).start()
            
        self.live_reel.see("end")

    def _pon_mining_loop(self):
        """The core PoNT logic loop running on a separate thread."""
        self.current_proof_packets = 0
        self.current_proof_bytes = 0
        
        while self.is_monitoring.is_set():
            # 1. Get new traffic delta from net_monitor
            proof_data = net_monitor.get_traffic_proof_delta(self.selected_adapters)
            self.current_proof_packets += proof_data['packets']
            self.current_proof_bytes += proof_data['bytes']

            # 2. Check for 15-minute block time
            time_elapsed = time.time() - self.last_mine_time
            if time_elapsed >= self.chain.mining_interval:
                # MINT A BLOCK
                new_block = self.chain.add_new_block({
                    "packets": self.current_proof_packets,
                    "bytes": self.current_proof_bytes
                })
                
                # Update GUI log (using after to safely interact with main thread)
                self.after(0, lambda b=new_block: self._log_block_mint(b))
                
                # Reset and update time
                self.current_proof_packets = 0
                self.current_proof_bytes = 0
                self.last_mine_time = time.time()
            
            time.sleep(1) # Check traffic and time every second

    def _log_block_mint(self, block):
        """Safely updates the live reel with new block data."""
        self.live_reel.insert("end", f"[{block.timestamp}] --- MINTED BLOCK {block.index:.2f} ---\n", "green_tag")
        self.live_reel.tag_config("green_tag", foreground="green")
        self.live_reel.insert("end", f"   Proof: {block.proof_of_traffic_data['packets']} packets. Reward: 150 #NetTra#\n")
        self.live_reel.insert("end", f"   Hash: {block.hash[:16]}...\n")
        self.live_reel.see("end")

    def _send_transaction(self):
        recipient = self.recipient_entry.get()
        amount = self.amount_entry.get()
        
        if not recipient or not amount.isdigit():
            self.live_reel.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] ERROR: Invalid recipient or amount.\n", "red_tag")
            self.live_reel.tag_config("red_tag", foreground="red")
            self.live_reel.see("end")
            return

        result = self.chain.add_transaction("MyWalletAddress", recipient, amount)
        self.live_reel.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] TX: {result}\n")
        self.live_reel.see("end")

    def _show_qr_code(self, event):
        """Simulates showing a QR code for a receive address."""
        receive_addr = "ProNetTra-Receive-Address-Example"
        self.qr_label.configure(text=f"QR Code for: {receive_addr}")
        self.live_reel.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] Displaying QR Code for {receive_addr}\n")
        self.live_reel.see("end")
        
    def _update_gui_stats(self):
        """Updates GUI elements (Labels) periodically."""
        # 1. Block and Packet Stats
        self.stats_labels["block"].configure(text=f"Current Block: {self.chain.get_latest_block().index:.2f}")
        self.stats_labels["packets"].configure(text=f"Packets (Interval): {self.current_proof_packets}")
        
        # Byte formatting
        if self.current_proof_bytes < 1024:
            byte_text = f"{self.current_proof_bytes} B"
        elif self.current_proof_bytes < 1024**2:
            byte_text = f"{self.current_proof_bytes / 1024:.2f} KB"
        else:
            byte_text = f"{self.current_proof_bytes / 1024**2:.2f} MB"
            
        self.stats_labels["bytes"].configure(text=f"Bytes (Interval): {byte_text}")
        
        # 2. Next Block Time
        time_left = self.chain.mining_interval - (time.time() - self.last_mine_time)
        if time_left < 0:
            time_str = "MINING NOW..."
        else:
            minutes = int(time_left // 60)
            seconds = int(time_left % 60)
            time_str = f"{minutes:02d}:{seconds:02d}"
        
        self.stats_labels["next_time"].configure(text=f"Next Block: {time_str}")
        
        # Schedule the next update
        self.after(500, self._update_gui_stats)