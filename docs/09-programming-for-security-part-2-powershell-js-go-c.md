# 09 - Programming for Security - Part 2 of 3: PowerShell, JavaScript, Go and C/C++

[09 - Programming for Security hub](./09-programming-for-security.md) · **Part 2 of 3: PowerShell, JavaScript, Go and C/C++** · [Part 3](./09-programming-for-security-part-3-secure-coding-habits.md)

> Covers sections 4-7: PowerShell, JavaScript/TypeScript, Go, C/C++.

## Learning outcomes

By the end of this part you should be able to:

- Read a PowerShell command and identify encoded or obfuscated intent.
- Explain the JavaScript event loop and where injection enters a Node application.
- Write a Go program with explicit timeouts and error handling.
- Explain a stack overflow and the protections that stop it.

---

<a id="powershell"></a>

## 4. PowerShell

Learn: cmdlets, pipeline objects (not text), modules, remoting, `Invoke-WebRequest`, `ConvertTo-Json`, WMI/CIM, security logging.

PowerShell is the Windows equivalent of "shell plus scripting language", with one architectural decision that changes everything: **the pipeline passes objects, not text**.

### Objects, not text

In Bash, `ls | grep log` works because `ls` prints text. In PowerShell, `Get-ChildItem | Where-Object Name -like '*log*'` works because `Get-ChildItem` emits `FileInfo` objects with real properties (`Name`, `Length`, `LastWriteTime`), and `Where-Object` tests a property. No parsing, no column alignment problems, no breakage on filenames with spaces. Formatting happens only at the edge, in `Out-File` or `ConvertTo-Json`.

```powershell
Get-Process | Get-Member          # what does each object have?
Get-Process | Select-Object -First 1 | Format-List *
```

`Get-Member` is the most useful command for learning PowerShell: when you do not know what a cmdlet returns, pipe it there.

### Cmdlets, parameters, and Get-Help

A **cmdlet** is a compiled .NET class with a `Verb-Noun` name (`Get-NetTCPConnection`, `Set-ItemProperty`). Commands are discovered by verb and noun, so `Get-Command *Service*` finds everything service-related. Parameters are named and typed, which gives validation and tab completion, and common parameters such as `-ErrorAction` (`Stop`, `SilentlyContinue`) appear on every cmdlet.

`Get-Help` is offline documentation: `Get-Help Get-WinEvent -Full`, `Get-Help Get-WinEvent -Examples`, `Get-Help about_Execution_Policies`. **Modules** package cmdlets: `Get-Module -ListAvailable`, `Import-Module ActiveDirectory`, `Install-Module` from the PowerShell Gallery. A module runs arbitrary code when imported, so installing one is a supply-chain decision.

### Reading the first example

```powershell
Get-NetTCPConnection -State Listen |
  Select-Object LocalAddress, LocalPort, OwningProcess,
    @{Name = 'Process'; Expression = { (Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue).ProcessName }} |
  Sort-Object LocalPort |
  Format-Table -AutoSize
```

`Get-NetTCPConnection -State Listen` returns one object per listening socket. `Select-Object` projects the properties you asked for and drops the rest. The `@{Name = ...; Expression = ...}` syntax is a **calculated property**: it runs a script block per object, here resolving the owning PID to a process name so the output is readable rather than a column of numbers. `-ErrorAction SilentlyContinue` covers the race where a process exited between the two calls. `Sort-Object` orders by port; `Format-Table` renders at the end.

That last point is the gotcha: `Format-Table` and `Format-List` produce formatting objects, not data. Piping formatted output into `Export-Csv` or `ConvertTo-Json` gives you garbage. Filter and select first, format last, never in the middle.

### Reading the second example

```powershell
Get-WinEvent -FilterHashtable @{LogName = 'Security'; Id = 4625} -MaxEvents 5000 |
  ForEach-Object {
    if ($_.Message -match 'Source Network Address:\s+(\S+)') { $Matches[1] } else { 'unknown' }
  } |
  Group-Object |
  Sort-Object Count -Descending |
  Select-Object -First 10 Name, Count
```

Event ID 4625 is a failed logon. `-FilterHashtable` filters inside the event log service, far faster than retrieving everything and filtering in PowerShell, and `-MaxEvents` caps the work. `ForEach-Object` runs the block per event; `-match` populates the automatic `$Matches` variable with the capture groups, so `$Matches[1]` is the source IP. The field label differs across Windows versions and locales, so verify against one real event before trusting the count. `Group-Object` with no property groups by the string itself, and `Select-Object` keeps the top ten.

### Execution policy is not a security boundary

`Get-ExecutionPolicy` returns `Restricted`, `AllSigned`, `RemoteSigned`, `Unrestricted`, or `Bypass`. It controls whether `.ps1` files may run, and it is a **user preference stored in the registry**, not an access control. Anyone who can run PowerShell can bypass it: `powershell -ExecutionPolicy Bypass -File x.ps1`, `Set-ExecutionPolicy Bypass` if they have the rights, or by pasting the script contents into an interactive session, which is not a file and is never checked. Treat it as protection against accidental double-clicks, nothing more.

### What defenders actually rely on

**Script block logging** (Event ID 4104) records the text of script blocks as they are compiled, including blocks created by `Invoke-Expression` and de-obfuscated content. It is the highest-value PowerShell control: it turns an obfuscated one-liner into readable source. **Module logging** (Event ID 4103) records pipeline execution and parameter values, showing what a script block did.

**Constrained Language Mode (CLM)** restricts the language to a safe subset: no arbitrary .NET type invocation, no `Add-Type`, limited property access. It is enforced by AppLocker or WDAC (Windows Defender Application Control) policy, not by the user, and it limits what a script can do rather than whether it may start.

**AMSI** (Antimalware Scan Interface) lets antivirus inspect content at execution time: script text passed to PowerShell, JScript, VBScript, and .NET assemblies loaded in memory. Because it scans after de-obfuscation but before execution, it defeats simple string concatenation and Base64 encoding. That is exactly why attackers obfuscate: not mainly to confuse humans, but to slip past static signatures and to land the payload after the scanner has already looked. AMSI is itself a target - `amsi.dll` can be patched in memory to report "clean" - which is why bypass attempts are a detection signal.

**Remoting** (`Invoke-Command`, `Enter-PSSession`) runs commands on other machines over WinRM, authenticated with Kerberos or NTLM. It is how administrators manage fleets and how attackers move laterally with stolen credentials. Traffic is encrypted, so detection depends on authentication logs and command-line telemetry, not packet inspection.

---

<a id="javascript"></a>

## 5. JavaScript / TypeScript

Learn: DOM, events, fetch/XHR, Node.js, npm ecosystem, module system, async/await.

JavaScript is the only language that runs inside every browser, which makes it the language of web vulnerabilities. You do not need to build frontends; you need to understand what the browser does with strings that came from an attacker.

### The DOM is the attack surface

The **DOM** is the browser's in-memory tree of the page. `document.body` is a node, `document.getElementById("msg")` finds a node by ID, and every element has properties (`textContent`, `innerHTML`, `href`, `src`) and methods (`appendChild`, `addEventListener`).

The critical distinction: `textContent` treats a string as **text**, while `innerHTML` treats it as **HTML and parses it**. Parsing creates elements, and elements can carry event handlers. That is the whole mechanism behind DOM-based XSS.

```javascript
const el = document.getElementById("msg");
el.textContent = "<b>hello</b>";   // shows the literal tags
el.innerHTML = "<b>hello</b>";     // renders bold text
```

### The event loop in one paragraph

JavaScript runs on one thread with an **event loop**. Synchronous code runs to completion on the call stack. Promise callbacks go to a **microtask queue** drained completely after the current task; timers, I/O, and events go to the **task queue** and run one at a time. This is why a long synchronous loop freezes the page and why `await` does not block the thread. It matters for security because code you assume "runs later" may run after other handlers have already changed the DOM.

### fetch and the same-origin policy

`fetch(url)` returns a promise for an HTTP response. The **same-origin policy** defines an origin as scheme plus host plus port: `https://app.example.com` and `https://api.example.com` are different origins.

The policy restricts *reading*, not *sending*. A script can send a cross-origin request - that is how CSRF works - but cannot read the response unless the server opts in with CORS (Cross-Origin Resource Sharing). `Access-Control-Allow-Origin: *` opens reads to everyone; reflecting the `Origin` header while allowing credentials is a common and serious misconfiguration.

```javascript
const resp = await fetch("/api/me", { credentials: "same-origin" });
if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
const user = await resp.json();
```

Always check `resp.ok`: `fetch` resolves for 404 and 500 too, and only network failures reject.

### XSS at the DOM level

```javascript
// Never do this: untrusted data into innerHTML
document.body.innerHTML = location.hash;
```

Take the URL `https://app.example.com/#<img src=x onerror=alert(document.cookie)>`. `location.hash` is the attacker-controlled string after `#`. Assigning it to `innerHTML` makes the HTML parser build an `img` element with a broken `src` and an `onerror` handler. The image fails to load, the browser fires `error`, and the handler runs - in the page's origin, with the page's cookies and its access to the API.

The detail that trips people up: a `<script>` tag inserted through `innerHTML` does **not** execute. Attackers use event-handler attributes (`onerror`, `onload`), `javascript:` URLs, or SVG (Scalable Vector Graphics) content. "We block `<script>`" is not a defense.

```javascript
// Safer: set text content
const params = new URLSearchParams(location.search);
const msg = document.getElementById("msg");
msg.textContent = params.get("name") ?? "";
```

`textContent` never parses markup, so the payload displays as characters. If you must render user HTML - a rich-text comment - sanitize it with a maintained library such as DOMPurify on a strict allowlist, or enable Trusted Types so the browser refuses raw string assignment to `innerHTML` at all.

The broader rule is **encode at the sink**. The same string is safe in an HTML body, dangerous in an attribute, dangerous in a `<script>` block, and dangerous in a URL. Context decides the encoding, and frameworks usually do it for you - which is why hand-built `innerHTML` is the usual culprit.

### npm is a supply chain

A modern project has hundreds of transitive dependencies, and installing them runs code.

- **Typosquatting**: `cross-env` has imitators like `crossenv`. One typo in `package.json` installs an attacker's package with your privileges.
- **`postinstall` scripts**: `npm install` runs lifecycle scripts from every dependency by default. A malicious package needs no vulnerability; it just runs during install. Use `npm ci --ignore-scripts` where the project allows it.
- **Maintainer takeover and protestware**: a package can change hands or intent between versions. A widely used package was once handed to a new maintainer who added a dependency that exfiltrated credentials; others have shipped code that deleted files on machines in specific countries. No CVE required.
- **Lockfiles**: `package-lock.json` records the exact resolved version and an integrity hash for every package in the tree. Commit it. `npm ci` installs strictly from the lockfile, so builds are reproducible and a silently republished version cannot slip in. `npm audit` checks the tree against advisories.

### TypeScript adds nothing at runtime

TypeScript types are erased at compile time. They catch mistakes while you write code and produce plain JavaScript for the browser. They validate nothing that arrives over the network: a `User` type does not make an attacker send a `User`. Validate untrusted data at the boundary with a schema library regardless of what the types claim.

---

<a id="go"></a>

## 6. Go

Learn: goroutines/channels, interfaces, error handling, standard library, `net/http`, building static binaries.

Why it matters: many modern security tools (and cloud infrastructure) are written in Go - Nuclei, NAABU, Trivy, Terraform, Kubernetes. Reading their source teaches both Go and security tooling design.

### Why Go shows up in security tooling

**Static binaries.** `go build` produces one executable with the runtime and dependencies inside. `CGO_ENABLED=0 go build` produces a fully static binary you can copy to a container or a target host with no interpreter and no shared library mismatch. That is why scanners ship as single files.

**Goroutines and channels.** A goroutine is a function running concurrently, started with `go f()`. It costs a few kilobytes, so tens of thousands are practical, unlike OS threads. Channels are typed pipes for passing values between goroutines, which gives concurrency without shared-memory locks.

**Errors are values.** Functions return `(result, error)` and you check the error immediately. No exceptions, no invisible control flow. Verbose, but you always know which line can fail.

**Interfaces.** An interface is a set of method signatures, and any type with those methods satisfies it automatically. `io.Reader` is one method, `Read([]byte) (int, error)`, which is why the same code reads a file, a socket, or an HTTP body.

### The HTTP client, line by line

```go
package main

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: fetch <url>")
		os.Exit(2)
	}

	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Get(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, "request failed:", err)
		os.Exit(1)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		fmt.Fprintf(os.Stderr, "unexpected status: %s\n", resp.Status)
		os.Exit(1)
	}

	body, err := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	if err != nil {
		fmt.Fprintln(os.Stderr, "read failed:", err)
		os.Exit(1)
	}
	fmt.Printf("%s %d bytes\n", resp.Status, len(body))
}
```

`client := &http.Client{Timeout: 10 * time.Second}` is the line that matters most. `http.Get` uses `http.DefaultClient`, which has **no timeout**, so a server that accepts the connection and never responds hangs your program forever. Build your own client.

`client.Get` returns a response and an error, checked on the next line, always. `defer resp.Body.Close()` schedules the close for when `main` returns; skipping it leaks the connection. The status check catches a successful request that returned a 500 - the same mistake `fetch` users make. `io.LimitReader(resp.Body, 1<<20)` caps the read at 1 MiB so a hostile or broken server cannot exhaust memory; `1<<20` is a bit shift for 1,048,576. `len(body)` is a byte count, not a character count.

### A worker pool

```go
package main

import (
	"fmt"
	"sync"
)

func worker(jobs <-chan int, results chan<- int, wg *sync.WaitGroup) {
	defer wg.Done()
	for job := range jobs {
		results <- job * job
	}
}

func main() {
	jobs := make(chan int, 10)
	results := make(chan int, 10)

	var wg sync.WaitGroup
	for i := 0; i < 3; i++ {
		wg.Add(1)
		go worker(jobs, results, &wg)
	}

	for i := 1; i <= 9; i++ {
		jobs <- i
	}
	close(jobs)

	go func() {
		wg.Wait()
		close(results)
	}()

	sum := 0
	for r := range results {
		sum += r
	}
	fmt.Println("sum of squares:", sum)   // 285
}
```

`jobs` and `results` are buffered, so sends do not block immediately. `worker` takes `<-chan` (receive only) and `chan<-` (send only), which documents intent and prevents a worker from writing to the job queue. `range jobs` ends when the channel is closed. `wg.Add(1)` before each `go` with `defer wg.Done()` inside the worker is the standard pairing; `wg.Wait()` blocks until all three finish, and only then is `results` closed. Close a channel from the sender side, once - closing from a receiver, or twice, panics.

This shape - fixed workers, a queue, a results channel, a closer goroutine - is how scanners bound concurrency. Swap `job * job` for an HTTP request and you have a scanner that does not open 50,000 sockets at once.

---

<a id="cpp"></a>

## 7. C / C++

Learn: pointers, memory layout, stack/heap, undefined behavior, compilation, debugging with gdb/WinDbg.

Why it matters:

- Buffer overflows, use-after-free, format strings, and integer overflows only make sense when you know memory.
- Malware and rootkits are often native code.
- Reverse engineering output (Ghidra/IDA) is closer to C than to Python.

### Memory layout

A process's address space is divided into regions with different permissions.

| Region | Holds | Typical permissions |
| --- | --- | --- |
| **Text** | Machine code, read-only constants | read + execute |
| **Data** | Globals and statics with a non-zero initial value | read + write |
| **BSS** | Globals and statics initialized to zero | read + write |
| **Heap** | Memory from `malloc`/`new`; grows upward | read + write |
| **Stack** | Function frames: locals, saved registers, return addresses; grows downward | read + write |

The stack sits at high addresses and grows down; the heap sits above BSS (Block Started by Symbol) and grows up; ASLR (Address Space Layout Randomization) randomizes the stack and library bases per run. Text is read-only and executable; the stack is writable but not executable on a modern system.

**Pointers** hold an address. `int *p = &x` stores the address of `x`; `*p` dereferences it. Pointer arithmetic moves in units of the pointed-to type: `p + 1` advances by `sizeof(int)`. A pointer does not know how large its target is, which is why passing an array to a function passes only a pointer and loses the length.

**Null termination.** C strings are `char` arrays ending in a `\0` byte. The length is not stored; it is found by scanning. `strlen("abc")` is 3, but the array occupies 4 bytes. Every function in `<string.h>` relies on that terminator, so a buffer with no `\0` makes `printf("%s", buf)` read past the end until it happens to find one.

**`malloc` and `free`.** `malloc(n)` returns `n` bytes of uninitialized heap memory or `NULL`; `free` returns it. The programmer owns the lifetime, and the three classic bugs follow: **use-after-free**, **double free**, and **memory leak**.

**Undefined behavior.** The standard says some operations have no defined result: signed overflow, out-of-bounds access, use after free, dereferencing `NULL`, reading uninitialized memory. The compiler may assume they never happen and optimize accordingly, including deleting the check you wrote to catch them. "It worked on my machine" is not evidence of correctness.

### A deliberate overflow, byte by byte

```c
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    char name[8];
    if (argc < 2) {
        return 1;
    }
    strcpy(name, argv[1]);
    printf("hello, %s\n", name);
    return 0;
}
```

`strcpy` copies until it finds a `\0`. It has no idea how big the destination is, so the copy length is controlled entirely by the input.

In `main`, the compiler places `name` at a fixed offset below the frame pointer, followed by the saved frame pointer and then the return address:

```text
higher addresses
  +------------------+
  | return address   |  rbp + 8
  +------------------+
  | saved rbp        |  rbp + 0
  +------------------+
  | name[0..7]       |  rbp - 8
  +------------------+
lower addresses
```

Compile with `gcc -fno-stack-protector -no-pie -o vuln vuln.c` and run only in a lab VM. Run `./vuln AAAAAAAA` (8 bytes): bytes 0-7 fill `name`, the terminator lands at `rbp`, and it prints `hello, AAAAAAAA`.

Run `./vuln AAAAAAAAAAAAAAAA` (16 bytes): bytes 0-7 fill `name`, and bytes 8-15 overwrite the saved frame pointer with `0x4141414141414141`. The terminator is byte 16, which lands on the low byte of the return address. The function epilogue (`leave`, then `ret`) then uses a corrupted frame pointer and a corrupted return address, so the process crashes. Confirm this on your own build with `gdb` before relying on it.

The `\0` matters: `strcpy` copies the terminator, so 16 characters write 17 bytes. That 17th byte is why the crash happens even though the saved frame pointer is a clean pattern.

### The safe replacement

```c
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    char name[8];
    if (argc < 2) {
        return 1;
    }
    int written = snprintf(name, sizeof name, "%s", argv[1]);
    if (written < 0 || (size_t)written >= sizeof name) {
        fprintf(stderr, "name too long\n");
        return 1;
    }
    printf("hello, %s\n", name);
    return 0;
}
```

`snprintf` takes the destination size, never writes more than `size - 1` bytes plus the terminator, and returns the length it *would* have written. Comparing that to `sizeof name` detects truncation instead of silently accepting it. Passing `%s` with the input as an argument also avoids the format-string bug you get from `printf(argv[1])`.

Do not reach for `strncpy` as a drop-in: it does not guarantee a terminator when the source is at least as long as the destination, which replaces one bug with another. `strlcpy` is the right function, and glibc added `strlcpy` and `strlcat` in version 2.38 (2023). Older glibc versions, and many non-glibc C libraries, do not have it.

### Mitigations and how to check them

| Mitigation | What it does | Compiler flag |
| --- | --- | --- |
| **Stack canary** | Random value before the saved return address, checked on return | `-fstack-protector-strong` |
| **NX / DEP** | Marks the stack non-executable so injected shellcode cannot run | `-z noexecstack` (default) |
| **ASLR** | Randomizes stack, heap, and library addresses per run | kernel setting; `-fPIE -pie` for the binary |
| **PIE** | Loads the executable at a random base | `-fPIE -pie` |
| **RELRO** | Makes the GOT read-only after relocation, blocking GOT overwrite | `-Wl,-z,relro,-z,now` (full) |
| **FORTIFY_SOURCE** | Adds bounds checks to libc functions | `-O2 -D_FORTIFY_SOURCE=2` |

```bash
checksec --file=./vuln
readelf -h ./vuln | grep Type                  # DYN is PIE, EXEC is not
readelf -lW ./vuln | grep GNU_STACK            # RW is NX, RWE is executable stack
readelf -dW ./vuln | grep -E 'BIND_NOW|FLAGS'  # full RELRO shows BIND_NOW
objdump -d ./vuln | grep -c 'fs:0x28'          # non-zero means a canary
```

`checksec` (from pwntools) prints all of these at once. On Windows the equivalents are `/GS`, `/DYNAMICBASE`, `/NXCOMPAT`, and `/guard:cf`; `dumpbin /headers` shows the resulting flags.

Mitigations are not a fix. They raise the cost of exploitation and turn some bugs into clean crashes, but a logic bug that writes attacker data into a function pointer still wins. The fix is the bounds check.

Study safely: write deliberately buggy programs in a VM and observe crashes, then fix them. Never point these techniques at systems you do not own.
