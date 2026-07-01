#!/usr/bin/env python3
# ====================================================
#  TIKTOK AUTO VIEWER - PRO EDITION
#  Chạy trên GitHub Codespace / Linux
#  Cần cài: pip install requests fake-useragent colorama
# ====================================================

import requests
import random
import time
import os
import sys
from fake_useragent import UserAgent
from threading import Thread, Lock
from colorama import init, Fore, Back, Style
import re
import json

# Khởi tạo colorama
init(autoreset=True)

# ==================== CẤU HÌNH ====================
VIDEO_URL = "https://www.tiktok.com/@username/video/1234567890"  # Thay link video của bạn
THREADS = 50          # Số luồng chạy
VIEWS_PER_THREAD = 20 # Số view mỗi luồng
DELAY_MIN = 0.3       # Giây chờ tối thiểu
DELAY_MAX = 1.0       # Giây chờ tối đa
USE_PROXY = False     # Bật proxy nếu có
PROXY_FILE = "proxies.txt"  # File chứa danh sách proxy (ip:port)

# ==================== BIẾN TOÀN CỤC ====================
success_count = 0
fail_count = 0
lock = Lock()
proxies = []

# ==================== BANNER ====================
def banner():
    os.system('clear' if os.name == 'posix' else 'cls')
    print(f"""
{Fore.CYAN}╔════════════════════════════════════════════════════════════════╗
{Fore.CYAN}║{Fore.MAGENTA}                                                                                {Fore.CYAN}║
{Fore.CYAN}║{Fore.GREEN}     ████████╗██╗██╗  ████████╗ ██████╗ ██╗  ██╗    ██╗   ██╗██╗███████╗{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.GREEN}     ╚══██╔══╝██║██║  ╚══██╔══╝██╔═══██╗██║ ██╔╝    ██║   ██║██║██╔════╝{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.GREEN}        ██║   ██║██║     ██║   ██║   ██║█████╔╝     ██║   ██║██║███████╗{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.GREEN}        ██║   ██║██║     ██║   ██║   ██║██╔═██╗     ╚██╗ ██╔╝██║╚════██║{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.GREEN}        ██║   ██║██║     ██║   ╚██████╔╝██║  ██╗     ╚████╔╝ ██║███████║{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.GREEN}        ╚═╝   ╚═╝╚═╝     ╚═╝    ╚═════╝ ╚═╝  ╚═╝      ╚═══╝  ╚═╝╚══════╝{Fore.CYAN}    ║
{Fore.CYAN}║{Fore.MAGENTA}                                                                                {Fore.CYAN}║
{Fore.CYAN}║{Fore.YELLOW}                    TIKTOK AUTO VIEWER - PRO EDITION{Fore.CYAN}                            ║
{Fore.CYAN}║{Fore.CYAN}                    ⚡ MẠNH MẼ | ĐẸP | TỐI ƯU ⚡{Fore.CYAN}                                 ║
{Fore.CYAN}╚════════════════════════════════════════════════════════════════╝{Fore.RESET}
    """)

# ==================== LOAD PROXY ====================
def load_proxies():
    if not USE_PROXY:
        return []
    try:
        with open(PROXY_FILE, 'r') as f:
            proxies = [line.strip() for line in f if line.strip()]
        print(f"{Fore.GREEN}[+] Đã tải {len(proxies)} proxy{Fore.RESET}")
        return proxies
    except:
        print(f"{Fore.RED}[-] Không tìm thấy file proxy. Tắt proxy.{Fore.RESET}")
        return []

# ==================== HÀM LẤY VIDEO ID ====================
def get_video_id(url):
    patterns = [
        r'/video/(\d+)',
        r'video_id=(\d+)',
        r'v=(\d+)'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

# ==================== HÀM TẠO HEADERS ====================
def get_headers():
    ua = UserAgent()
    return {
        "User-Agent": ua.random,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0"
    }

# ==================== HÀM MÔ PHỎNG VIEW ====================
def send_view(video_id, proxy=None):
    global success_count, fail_count
    
    try:
        # URL mô phỏng view (cần tìm API thực tế)
        view_url = f"https://www.tiktok.com/video/{video_id}"
        headers = get_headers()
        proxies = {"http": proxy, "https": proxy} if proxy else None
        
        # Gửi GET request
        response = requests.get(view_url, headers=headers, proxies=proxies, timeout=10)
        
        if response.status_code in [200, 302, 301]:
            with lock:
                success_count += 1
            return True
        else:
            with lock:
                fail_count += 1
            return False
            
    except Exception as e:
        with lock:
            fail_count += 1
        return False

# ==================== HÀM CHẠY ĐA LUỒNG ====================
def worker(video_id, view_count, proxy_list):
    for i in range(view_count):
        proxy = random.choice(proxy_list) if proxy_list else None
        send_view(video_id, proxy)
        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

# ==================== HIỂN THỊ TIẾN TRÌNH ====================
def show_progress(total, interval=0.5):
    global success_count, fail_count
    start_time = time.time()
    
    while True:
        elapsed = time.time() - start_time
        done = success_count + fail_count
        percent = (done / total) * 100 if total > 0 else 0
        
        # Tạo thanh tiến trình
        bar_len = 40
        filled = int(bar_len * done / total) if total > 0 else 0
        bar = "█" * filled + "░" * (bar_len - filled)
        
        print(f"\r{Fore.CYAN}[{bar}] {percent:.1f}%{Fore.RESET} | "
              f"{Fore.GREEN}✅ {success_count}{Fore.RESET} | "
              f"{Fore.RED}❌ {fail_count}{Fore.RESET} | "
              f"{Fore.YELLOW}⏱️ {elapsed:.1f}s{Fore.RESET}", end="")
        
        if done >= total:
            print()
            break
        time.sleep(interval)

# ==================== MAIN ====================
def main():
    banner()
    
    # Kiểm tra link
    video_id = get_video_id(VIDEO_URL)
    if not video_id:
        print(f"{Fore.RED}[-] Link video không hợp lệ!{Fore.RESET}")
        print(f"{Fore.YELLOW}VD: https://www.tiktok.com/@username/video/1234567890{Fore.RESET}")
        return
    
    # Load proxy
    proxy_list = load_proxies() if USE_PROXY else []
    
    total_views = THREADS * VIEWS_PER_THREAD
    print(f"{Fore.CYAN}[*] Video ID: {video_id}{Fore.RESET}")
    print(f"{Fore.CYAN}[*] Số luồng: {THREADS}{Fore.RESET}")
    print(f"{Fore.CYAN}[*] View mỗi luồng: {VIEWS_PER_THREAD}{Fore.RESET}")
    print(f"{Fore.CYAN}[*] Tổng view dự kiến: {total_views}{Fore.RESET}")
    print(f"{Fore.CYAN}[*] Proxy: {len(proxy_list)} proxy{Fore.RESET}")
    print(f"{Fore.YELLOW}[*] Bắt đầu... (Nhấn Ctrl+C để dừng){Fore.RESET}\n")
    
    # Tạo luồng
    threads = []
    for _ in range(THREADS):
        t = Thread(target=worker, args=(video_id, VIEWS_PER_THREAD, proxy_list))
        t.daemon = True
        t.start()
        threads.append(t)
    
    # Hiển thị tiến trình
    try:
        show_progress(total_views)
    except KeyboardInterrupt:
        print(f"\n{Fore.RED}[!] Đã dừng bởi người dùng{Fore.RESET}")
    
    # Chờ các luồng kết thúc
    for t in threads:
        t.join(timeout=2)
    
    # Tổng kết
    print(f"\n{Fore.GREEN}════════════════════════════════════════════════════════════════{Fore.RESET}")
    print(f"{Fore.GREEN}  ✅ KẾT THÚC!{Fore.RESET}")
    print(f"{Fore.GREEN}  ✅ Thành công: {success_count}{Fore.RESET}")
    print(f"{Fore.RED}  ❌ Thất bại: {fail_count}{Fore.RESET}")
    print(f"{Fore.YELLOW}  📊 Tỷ lệ thành công: {(success_count/(success_count+fail_count)*100) if (success_count+fail_count)>0 else 0:.1f}%{Fore.RESET}")
    print(f"{Fore.GREEN}════════════════════════════════════════════════════════════════{Fore.RESET}")

if __name__ == "__main__":
    main()
