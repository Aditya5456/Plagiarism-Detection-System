# Plagiarism Detector in Javascript

## 📌 Project Overview
The **Plagiarism Detector** is a Javascipt application that compares text documents and detects similarities between them.  
It helps identify copied content by calculating a **similarity percentage** between two or more files.

This project demonstrates the use of **Object-Oriented Programming (OOP)** concepts, **file handling**, and **string processing** in Java.

---

## ⚙️ Features
- Read and process multiple text files.
- Tokenizes text and removes punctuation.
- Calculates similarity percentage between files using:
  - Token Matching
  - (Optional: Cosine Similarity / LCS)
- Displays results clearly in console or GUI (JavaFX).
- Optional: Generates a report of file similarities.

---

## 💡 Technologies Used
- **Programming Language:** Javascipt
- **Libraries:** Java Standard Library (java.io, java.util)
- **Optional GUI:** JavaFX or Swing
- **Algorithm Concepts:** String processing, Set operations, Collections, LCS / Cosine Similarity

---

## 📂 Project Structure
Plagiarism-Detector/
├── src/
│ ├── FileReaderUtil.java
│ ├── TextProcessor.java
│ ├── SimilarityChecker.java
│ └── PlagiarismDetector.java
├── README.md
└── sample_files/
├── file1.txt
└── file2.txt
