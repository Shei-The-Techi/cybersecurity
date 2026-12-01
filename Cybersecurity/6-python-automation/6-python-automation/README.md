<p align="center">
  <img src="../assets/logo.png" alt="Logo" width="120">
</p>

# 6. Python Automation

This module is about using Python to turn repeated security tasks into scripts that anyone can run the same way every time. The notes below explain the ideas behind the work, written so that readers without a technical background can follow them. The hands on project follows the notes.

## Projects

| Project | What it does | Skills practiced |
| --- | --- | --- |
| [6.1 Subdomain Recon Automation](6.1-africahackon-subdomain-recon-automation/report.md) | Finds the subdomains of a domain, checks which ones are live and can send a summary alert to Discord | Python scripting, command line options, working with external tools, input validation, error handling, safe handling of secrets |

## Why automate security work

Security tasks are often repetitive. Running the same tools by hand, copying results between them and cleaning up the output takes time and invites mistakes. A script does the same steps in the same order each time, records what it found, and can be shared with a team. Automation does not replace understanding, which is why each tool in this module was first run by hand before it was scripted.

## Reconnaissance in plain language

Reconnaissance means learning what exists before deciding what to protect or test. A typical early question is: what web addresses does this organization have?

| Type | Meaning | Example in this module |
| --- | --- | --- |
| Passive | Gathers information from public sources without sending requests to the target | subfinder listing subdomains from public records |
| Active | Sends requests to the target to see how it responds | httpx checking which names answer web requests |

Finding a name in public records does not mean a website is running there. That is why the second step, checking which names are live, matters.

## Python building blocks used

| Building block | What it does | Where it is used in the project |
| --- | --- | --- |
| `argparse` | Reads options typed after the command | `-d` for the domain and `-o` for the output folder |
| `subprocess` | Runs another program from Python | Running subfinder and httpx |
| `shutil.which` | Checks whether a tool is installed | Failing early with a clear message |
| `re` | Matches text against a pattern | Checking that the domain looks valid |
| `os` | Works with folders and environment variables | Creating the output folder and reading the webhook address |
| `sys` | Ends the script with a status code | Stopping after an error |
| `json` and `urllib` | Build and send a web request | Sending the Discord alert |
| `try` and `except` | Catch an error and respond to it | Tool failures, file problems and failed alerts |

## Safe scripting habits

1. **Check input before using it.** The domain is matched against a pattern first, so text such as `vulnweb.com; ls` is rejected.
2. **Build commands as lists.** Passing the command to `subprocess` as separate pieces means the input is never read as extra commands.
3. **Keep secrets out of code.** The Discord address works like a password, so it lives in an environment variable and never in the script, the screenshots or the repository.
4. **Fail early and clearly.** The script checks for its tools before doing any work and explains problems in plain language.
5. **Test the failure paths.** A script is only trustworthy if it also behaves well when something goes wrong.

## How a script reports success or failure

Every program finishes with a number called a return code. A return code of 0 means success and any other number means something went wrong. The script reads the return code of subfinder and httpx, and it ends with 1 after an error, so other tools can tell whether it succeeded.

## Alerts and webhooks

A webhook is a private web address that lets a program post a message into a channel, such as Discord. It is a simple way to be told when a long task finishes without watching the screen. Because anyone who holds the address can post to the channel, it is treated as a secret.

## Quick revision questions

**What is subdomain enumeration and why does it matter?**
It is listing the subdomains of a domain. It matters because forgotten or poorly protected subdomains are an easy way in, and you cannot protect what you do not know about.

**What is the difference between passive and active reconnaissance?**
Passive reconnaissance uses public sources without contacting the target, as subfinder does. Active reconnaissance sends requests to the target, as httpx does when it checks which hosts are live.

**Why is a command passed to `subprocess` as a list?**
So the input is treated as separate arguments and never interpreted as extra commands, which helps prevent command injection. Checking the input first also stops values that start with a hyphen from being mistaken for a tool option.

**Why is the webhook address kept in an environment variable?**
It works like a password. Keeping it out of the code and the repository stops others from posting to the channel.

**What does a return code of 0 mean?**
The program finished successfully.

**Why check for a tool with `shutil.which` before running it?**
To stop early and give a clear message if the tool is missing, instead of failing in the middle of the work.

**What does `if __name__ == "__main__":` do?**
It runs the main function only when the file is run directly. It also lets you load the script as a module and test a single function on its own.

**What bug appeared in the project and how was it fixed?**
Running the script twice into the same folder made the list grow from 519 to 1038 lines, because subfinder adds to an existing output file. The fix was to have the script capture subfinder's output and write the file itself, so every run starts fresh.

**Why verify a surprising result with a second method?**
A single tool can be wrong or limited. Only 3 of about 518 names were live, so the result was rechecked with a longer wait, retries and curl before it was trusted.
