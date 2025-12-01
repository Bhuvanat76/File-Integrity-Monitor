# Advanced File Integrity Monitor

A simple and efficient Python tool that monitors files and folders for changes using cryptographic hashing.  
This project detects **new**, **modified**, and **deleted** files in real time and logs all events.

---

## 🚀 Features
- Monitor one or more folders/files
- Detect:
  - New files
  - Modified files
  - Deleted files
- Supports multiple hash algorithms:
  - sha256 (default)
  - sha1
  - md5
  - sha512
- Logs all changes with timestamps
- Export a baseline snapshot of current hashes
- No external libraries required

---

## 📦 Project Structure
FileIntegrityMonitor/
│
├─ monitor.py # Main script
├─ example_files/ # Folder to test monitoring
├─ .gitignore # Git ignore rules
└─ README.md # Project documentation

## 🛠️ How to Run

### Monitor a folder (default: sha256)

python3 monitor.py -p example_files

▶ Monitor multiple paths
- python3 monitor.py -p example_files,/home/user/notes.txt

▶ Use a different hash algorithm
- python3 monitor.py -p example_files -a sha512

▶ Export current hashes and exit
- python3 monitor.py -p example_files --export-snapshot baseline.txt


📤 Example Output

When a new file is created:

[NEW FILE] /path/to/newfile.txt
Hash: 8f1f3a394fc...

When a file is modified:

[CHANGED] /path/to/file.txt
Old: 1a4c09...bc3f
New: 93f0ac...1d72

When a file is deleted:

[DELETED] /path/to/delete_me.txt

▶ All events are stored in:

- hashes_history.txt

🧠 How It Works (Short Explanation)

1)The script scans files in the given path(s).

2)It computes their cryptographic hash.

3)Every second, it checks if the file has:
- changed
- been deleted
- been newly created

4)Any event is printed and written to a log file.

📋 Requirements

Python 3.x

Works on Linux, macOS, and Windows

👤 Author

Bhuvan A T
MSc Cyber Security Student
