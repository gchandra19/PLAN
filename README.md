# PLAN
# 5-Month Senior AI Infrastructure & Production Engineering Study Plan
## 1. 5-Month Milestone Overview
This execution roadmap transforms your existing DevOps foundation into a highly focused, resource-aware systems and AI distribution framework. The 5-month timeline is split into 4 clear phases matching your targeted loops:

| Phase | Core Target Area | Key Goal | Core Technical Pillars |
|---|---|---|---|
| Phase 1 (Months 1–2) | Systems & OS Internals | Eliminate IDE dependency | Linux kernel execution paths, resource streaming, raw file I/O scripts. |
| Phase 2 (Month 3) | Transport Layer Mechanics | Master packet-level flows | TCP state transitions, windowing scaling algorithms, high-throughput BGP routing. |
| Phase 3 (Month 4) | Distributed AI Clusters | Scale from 1 to 10,000 GPUs | Collective communication primitives, RoCE v2, InfiniBand network fabrics. |
| Phase 4 (Month 5) | Inference Optimization & Math | Defend design costs | PagedAttention, checkpoint math, full 3-hour loop simulations. |


[Meta Production Engineer Interview (questions, prep, process ...](https://igotanoffer.com/blogs/tech/facebook-production-engineer-interview)
[Meta Production Engineer Interview (questions, prep, process ...](https://igotanoffer.com/blogs/tech/facebook-production-engineer-interview)
[Top 23 Distributed Systems Interview Questions (2026)](https://www.datainterview.com/blog/distributed-systems-interview-questions)

You can monitor hiring criteria updates and baseline expectations via the official [Meta Careers Portal](https://www.metacareers.com/swe-prep-onsite/) and specialized trackers on [Interview Coder OpenAI Guides](https://www.interviewcoder.co/blog/openai-interview-process).
## 2. Phase 1: Systems Programming & Linux Internals (Months 1–2)
Focus on mastering raw code execution and core Linux operating system subsystems. You must practice writing code on a clean, blank surface without autocomplete buffers.
## Daily 120-Minute Time Allocation:

* Module 1 (50 Mins): Systems Programming drills. Write scripts to parse multiline log files, search text streams, or manage multi-threaded task queues.
* Module 2 (30 Mins): Linux Internals labs. Troubleshoot artificially broken local processes via standard CLI tool suites.
* Module 3 (30 Mins): Study kernel memory layouts, virtual file systems, signal flags, and process state isolation mechanics.
* Module 4 (10 Mins): Fast mathematical calculations for local process memory consumption, disk write times, and memory limits.

## Weekly Curriculum Breakdown:

* Weeks 1–2: High-Performance File I/O & Buffers. Read file systems in blocks rather than loading full files directly into memory to prevent Out-of-Memory (OOM) faults. Practice log string parsing and tracking email frequencies.
* Weeks 3–4: Concurrency, Workers & Primitive Synchronization. Build thread and process pools. Correctly implement mutexes, semaphores, and condition variables to manage resources safely without deadlocks.
* Weeks 5–6: Process Execution and the /proc Subsystem. Drill down into parent-child signals ($SIGCHLD$, $SIGKILL$, $SIGTERM$). Explore file descriptor allocations inside /proc/[pid]/fd/ to catch resource leaks.
* Weeks 7–8: Memory Subsystems & System Calls. Study how the kernel manages memory via the swap space and pages. Trace user-space to kernel-space transition states using strace and check virtual map limits.

## 3. Phase 2: Core Networking & Transport Layer Mechanics (Month 3)
Transition from simple network interfaces to high-throughput transport layer engineering and distributed network design.
## Daily 120-Minute Time Allocation:

* Module 1 (50 Mins): Socket-level programming. Implement custom client-server architectures over raw TCP/UDP sockets using asynchronous I/O frameworks.
* Module 2 (30 Mins): Live network forensics. Read packet traces with tcpdump, parse state errors, and diagnose route loops.
* Module 3 (30 Mins): Deep theoretical exploration of routing protocols, state machines, and window sizes.
* Module 4 (10 Mins): Networking math calculations covering maximum segment sizes, bandwidth-delay products ($BDP = bandwidth \times latency$), and link saturation limits.

## Weekly Curriculum Breakdown:

* Weeks 9–10: TCP State Machines & Flow Optimization. Analyze packet streams across handshake stages ($SYN$, $ACK$, $FIN$). Master sliding window management, window scaling flags, and congestion avoidance algorithms (Cubic, BBR).
* Weeks 11–12: Network Routing & Infrastructure Control Planes. Deep dive into Border Gateway Protocol (BGP) route advertisements, Anycast distribution setups, DNS configuration limits, and load balancer health checks.

## 4. Phase 3: Distributed AI Training & GPU Clustering (Month 4)
Advance into specialized high-performance computing infrastructures designed specifically to train foundational AI models across thousands of nodes.
## Daily 120-Minute Time Allocation:

* Module 1 (50 Mins): Distributed programming. Build mock communication rings or write Python scripts that emulate sharded parameter distributions across clusters.
* Module 2 (30 Mins): AI cluster diagnostic labs. Debug common hardware anomalies such as NVIDIA driver crashes, NCCL environment timeouts, and device plugin misallocations.
* Module 3 (30 Mins): Deep architectural analysis of multi-GPU topologies, remote direct memory access protocols, and collective communication strategies.
* Module 4 (10 Mins): Parallel training math. Calculate tensor slicing dimensions, model parameters distributed over multi-node topologies, and communication-to-computation ratios.

## Weekly Curriculum Breakdown:

* Weeks 13–14: Advanced Hardware Networks & Direct Memory Access. Study Remote Direct Memory Access over Converged Ethernet (RoCE v2) alongside InfiniBand network designs. Understand how GPUDirect RDMA circumvents host CPU operations to maximize cross-node memory speeds.
* Weeks 15–16: Collective Communication Primitives & Model Sharding. Analyze topology-aware communication rings like All-Reduce, All-Gather, and Reduce-Scatter. Study how standard frameworks manage data parallelism, tensor parallelism, and Fully Sharded Data Parallel (FSDP) execution layers.

## 5. Phase 4: Inference Engines, Capacity Math & Simulations (Month 5)
Finalize preparation by optimizing live inference systems and executing realistic full-loop interview practice rounds.
## Daily 120-Minute Time Allocation:

* Module 1 (50 Mins): High-efficiency pipeline script mock exams under strict time limits.
* Module 2 (30 Mins): System design architecture deep dives for hyperscale ML infrastructure deployments.
* Module 3 (30 Mins): Analyzing specialized runtime engine layers, memory optimization configurations, and file systems.
* Module 4 (10 Mins): High-density capacity planning math drills.

## Weekly Curriculum Breakdown:

* Weeks 17–18: Runtime Inference Engines & Memory Allocation. Study the root causes of internal memory fragmentation inside Key-Value caches. Master how PagedAttention strategies allocate non-contiguous memory blocks efficiently to boost token processing capacity. Analyze request handling optimizations within serving layers like Triton Inference Server.
* Week 19: Storage Pipelines & Checkpoint Verification Math. Calculate data payload limits when saving states across distributed networks. Evaluate storage throughput thresholds for parallel data architectures (Lustre, Weka) to prevent I/O bottlenecks during checkpoint steps.
* Week 20: Full-Loop Interview Simulation. Conduct comprehensive, timed 3-hour mock interview simulations. Practice translating abstract issues into structured architectural system designs using clear plain-text formats.

## Crucial Capacity Formula References:
Use these foundational formulas for your Module 4 daily mathematics drills:

* Model VRAM Footprint for FP16 Training:
$$\text{Memory}_{\text{bytes}} = \text{Parameters} \times 16$$ (Accounting for 2 bytes for weights, 2 bytes for gradients, and 12 bytes for Adam optimizer states).
* Bandwidth Delay Product (BDP):
$$BDP = \text{Bandwidth (bits/sec)} \times \text{Round-Trip Time (sec)}$$ 
* KV Cache Sizing Per Token per User Layer:
$$\text{KV-Size} = 2 \times \text{Layers} \times \text{Heads} \times \text{Head-Dim} \times 2 \text{ bytes}$$ 


