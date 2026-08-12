## 📅 WEEK 1: Core Kernel Mechanics & Process Internals
*Focus: How Linux manages execution boundaries, memory spaces, and application constraints.*

### 🔑 Core Concepts to Master
* **System Call Lifecycle:** Context switching overhead, user-to-kernel space transitions (`sysenter`/`sysexit`).
* **Process vs. Thread Memory Layout:** Virtual Memory management, Page Tables, MMU operations, and Page Faults (Minor vs. Major).
* **Linux Namespaces & Cgroups:** The low-level kernel primitives (`clone`, `unshare`) driving container isolation and resource throttling.
* **The Linux Scheduler (CFS):** Understanding CPU run-queues, voluntary vs. involuntary context switches, and CPU affinity.

### 📺 Essential Video Playlist
* 🎥 **"Linux System Calls: Introduction"** by *Liz Rice* (Excellent visual mapping of the user-kernel privilege boundary).
* 🎥 **"Cgroups, namespaces, and beyond: what are containers made of?"** by *Jerome Petazzoni* (The definitive structural breakdown of container boundaries).
* 🎥 **"Containers From Scratch"** by *Liz Rice* (Watch her build a container tool using raw Go system primitives).
* 🎥 **"What is Virtual Memory and why do we need it?"** by *Computerphile* (A crisp foundational baseline on page mapping).

### 🛠️ Rocky Linux Verification Drill
```bash
# Install tracing utilities
sudo dnf install -y strace psmisc

# Drill 1: Trace the system calls of a process
strace -c ls /

# Drill 2: Look at the raw kernel cgroup boundaries for your current shell
cat /proc/self/cgroup

# Drill 3: View the virtual memory mapping regions of a live process
pmap \$\$
```

---

## 📅 WEEK 2: The Linux Networking Stack (Low-Level)
*Focus: The structural lifecycle of a network packet from physical hardware to the application layer.*

### 🔑 Core Concepts to Master
* **The Packet Ingestion Pipeline:** NIC ➔ Ring Buffer (DMA) ➔ Hardware Interrupt (IRQ) ➔ SoftIRQ (`ksoftirqd`) ➔ IP/TCP processing ➔ Socket Receive Buffer (`sk_buff`).
* **TCP State Machine & OS Performance Tuning:** Handshake tracking, Ephemeral Port Exhaustion, and kernel boundaries (`tcp_max_syn_backlog`, `somaxconn`).
* **Modern Networking Mechanics:** Why standard `iptables` rules break at scale, and how **eBPF** and **XDP** execute high-performance logic directly inside the kernel driver space.

### 📺 Essential Video Playlist
* 🎥 **"The Journey of a Packet Through the Linux Network Stack"** by *Julia Evans* (Visual trace of data blocks moving through layers).
* 🎥 **"Black Arts of Linux Host Network Tuning"** (Search for Netflix or Cloudflare engineering presentations on high-throughput Linux network stacks).
* 🎥 **"What is eBPF and XDP?"** by *Isovalent / Liz Rice* (Critical for modern AI infrastructure tracks leveraging high-speed fabrics).
* 🎥 **"Architecting Cloud Infrastructure with BGP Anycast"** (High-level routing concepts vital for Systems Design modules).

### 🛠️ Rocky Linux Verification Drill
```bash
# Install modern network utilities
sudo dnf install -y iproute tcpdump

# Drill 1: Check hardware interface ring buffer sizing and drops
ethtool -S \$(ip -br link | awk '{print \$1}' | grep -v lo | head -n 1)

# Drill 2: View live internal TCP socket metrics (RTT, cwnd, unacked)
ss -t -i

# Drill 3: Monitor system-wide network stack drops via kernel statistics
cat /proc/net/netstat | grep -E "TcpExt|ListenDrops|ListenOverflows"
```

---

## 📅 WEEK 3: Storage, I/O, & System Observability
*Focus: Virtual File Systems, block-level storage mechanics, and diagnosing server melting states in real time.*

### 🔑 Core Concepts to Master
* **The VFS & Linux I/O Stack:** Virtual File System boundaries, Page Cache mechanics (`dirty_pages`, `fsync` flushing), Block Layer scheduling, and NVMe optimization.
* **Storage Architectures:** Structural operational differences between B-Trees (Read-Optimized) and LSM-Trees (Write-Optimized log structures).
* **The USE Method:** Brendan Gregg’s high-yield diagnostic framework: **U**tilization, **S**aturation, and **E**rrors.
* **The Core SRE Diagnostic Matrix:** Tactical production mastery of `top`/`htop`, `vmstat`, `iostat`, `lsof`, and `tcpdump`.

### 📺 Essential Video Playlist
* 🎥 **"Linux Systems Performance"** by *Brendan Gregg* (The gold-standard baseline presentation for systems engineers).
* 🎥 **"Shouting at Databases"** by *Brendan Gregg* (Excellent study of structural disk execution anomalies under high stress).
* 🎥 **"Debugging Linux Performance in 60 Seconds"** by *Netflix Engineering* (The exact operational pipeline for triaging production box failures).
* 🎥 **"How Linux File Systems Work"** (Search for deep dives on Ext4/XFS filesystem layout boundaries).

### 🛠️ Rocky Linux Verification Drill
```bash
# Install observability toolset
sudo dnf install -y sysstat htop iotop

# Drill 1: Check memory, swap, system traps, and CPU context switches in real time
vmstat 1 5

# Drill 2: Monitor block device utilization, throughput, and queue saturation
iostat -xz 1 5

# Drill 3: Inspect the system memory page cache allocations
free -h
```
### How to test your preparedness:
Before moving to the Week 4 System Design sprint, verify you can clearly explain the following failure state out loud to an interviewer:
> *"A high-throughput LLM server shows high user-space latency. CPU is at 20%, memory has 30GB free, and disk I/O is idle. However, `vmstat` shows a massive number of `cs` (Context Switches) and `ksoftirqd/X` processes are pinning specific CPU cores to 100%. Walk me through the kernel mechanics causing this problem and how you would fix it."*
