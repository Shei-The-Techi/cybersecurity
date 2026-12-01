# GitHub Upload Guide for Project 6

Structure inside this zip:

```
GITHUB-UPLOAD-GUIDE.md                       ← this guide, do not upload it
6-python-automation/
├── README.md
└── 6.1-africahackon-subdomain-recon-automation/
    ├── report.md                            ← images embedded inline, matching your format
    ├── subdomain_recon.py                   ← the finished script
    └── screenshots/                         ← 15 cleanly named, cropped screenshots
```

A few notes on how this was built, matching your convention:

* `6-python-automation/` mirrors `1-recon-and-footprinting/` and `2-network-fundamentals/`, the module folder itself.
* `6.1-africahackon-subdomain-recon-automation/` follows the same pattern as `1.1` and `2.1`, and describes what the work actually is instead of calling it an assignment. Future work in this module would be `6.2`, `6.3` and so on. If the program name in the folder should not be there, rename the folder before uploading.
* `README.md` at the module level holds the conceptual notes (reconnaissance basics, the Python building blocks, safe scripting habits and revision questions), so anyone browsing the repo gets oriented before diving into the hands on report.
* `report.md` opens with the two paragraph summary, then walks through the build with all 15 screenshots embedded at the point they are referenced.
* The script sits next to `report.md` so the report can link to it directly.
* The logo at the top of `README.md` and `report.md` points to `assets/logo.png` in your repo root, the same file your other modules reuse. If your module 1 report uses a different banner, tell me and I will match it.
* The screenshots were cropped to the useful part. The empty desktop space and the top panel were trimmed from the terminal captures. The webhook capture (`11`) keeps only the webhook setup, and the final run capture (`13`) keeps only the last run, so neither repeats what other screenshots already show. The Discord alert capture (`13b`) shows only the summary message.
* No webhook address appears in any screenshot. The terminal capture shows only the length of the address and the success code.
* The script contains no secrets. The webhook address is read from an environment variable at run time.

To upload

1. Extract the zip.
2. On GitHub, go into your repo, click Add file > Upload files.
3. Drag the whole `6-python-automation` folder in. Dragging the folder keeps its structure, while the Choose your files link selects only single files.
4. Wait until every file, including the screenshots, has finished loading.
5. Commit with a message like `Add python automation module (6.1 subdomain recon automation)`.
6. Open `6-python-automation/6.1-africahackon-subdomain-recon-automation/report.md` on GitHub and scroll through it to confirm every image displays. A broken image icon means a file name does not match, so rename the file and upload it again.

Upload from the extracted zip and not from your Kali project folder. Python creates a `__pycache__` folder there that does not belong in the repo.

If your browser does not keep subfolders when you drag, use Git instead. You will need a personal access token or an SSH key already set up.

```bash
git pull
git add 6-python-automation
git commit -m "Add python automation module (6.1 subdomain recon automation)"
git push
```

Once it is live, add one line to your top level `README.md` so visitors can find the module, in whatever format your other modules use there. For example:

```
* [6. Python Automation](6-python-automation/README.md)
```

If you paste your top level `README.md`, I can write that entry in the exact format of your existing ones.
