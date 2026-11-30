🏥 Hospital Emergency Management System
📌 Project Overview

The Hospital Emergency Management System is a Data Structures and Algorithms (DSA) based project designed to manage patients in a hospital emergency department.

The system registers patients, assigns severity levels, prioritizes emergency cases, and manages the waiting queue. Patients with the most critical conditions are called first to ensure that emergency cases receive immediate attention.

This project demonstrates the practical implementation of fundamental data structures and algorithms, including Linked Lists, Stacks, Quick Sort, and Binary Search.

🎯 Objectives
Register patients with unique patient IDs.
Assign severity levels to registered patients.
Prioritize patients based on the seriousness of their conditions.
Call the most critical patient first.
Maintain a waiting queue for patients.
Undo the last patient registration.
Search for patients using their unique ID.
Demonstrate the practical use of data structures and algorithms.
⚙️ Main Features
1. Patient Registration
Register new patients.
Store patient information such as ID, name, age, and severity level.
Assign a priority level to each patient.
2. Emergency Priority System
Patients are prioritized according to their severity level.
The most critical patient receives priority.
Quick Sort is used to arrange patients according to their severity.
3. Waiting Queue
Maintain a list of patients waiting for treatment.
Manage patients waiting to be called.
Call the highest-priority patient first.
4. Undo Last Registration
Undo the most recent patient registration.
Restore the system to its previous registration state.
A Stack is used to implement the undo functionality.
5. Search Patient
Search for a patient using their unique ID.
Binary Search is used to efficiently locate patients in sorted data.
🧠 Data Structures and Algorithms Used
Data Structure / Algorithm	Purpose
Linked List	Manage and store patient records and waiting queue
Stack	Undo the last patient registration
Quick Sort	Sort patients based on severity level
Binary Search	Search patients by their unique ID
🔄 System Workflow
Start the Hospital Emergency Management System.
Register a patient with their personal information and severity level.
Add the patient to the waiting queue.
Sort patients according to their emergency severity using Quick Sort.
Call the most critical patient first.
Search for a patient using their ID through Binary Search.
Undo the last registration if required.
Continue managing patients until the system is closed.
📊 Severity Levels

The system uses severity levels to determine patient priority.

Severity Level	Priority	Description
1	Critical	Life-threatening emergency
2	High	Serious medical condition
3	Medium	Requires medical attention
4	Low	Non-critical condition

Note: A lower severity number represents a higher priority.

⏱️ Time Complexity
Operation	Algorithm	Time Complexity
Patient Registration	Linked List	O(1)*
Undo Registration	Stack	O(1)
Priority Sorting	Quick Sort	O(n log n) average
Patient Search	Binary Search	O(log n)

Patient registration is O(1) when inserting at the head or using a maintained tail pointer.

🛠️ Technologies Used
Programming Language: [Add your language]
Data Structures: Linked List, Stack
Algorithms: Quick Sort, Binary Search
Development Environment: [Add your IDE]
🚀 How to Run
Clone or download this repository.
Open the project in your preferred IDE.
Compile the source code.
Run the main program.
Follow the menu instructions to manage emergency patients.
📋 Main Menu (Proposed)
Register New Patient
Display All Patients
Call Most Critical Patient
Display Waiting Queue
Undo Last Registration
Search Patient by ID
Exit
🎓 Academic Information

Project Title: Hospital Emergency Management System

Subject: Data Structures and Algorithms (DSA)

Project Type: University Semester Project

Purpose: To demonstrate the practical implementation of data structures and algorithms through a real-world hospital emergency management scenario.

👨‍💻 Contributors
Student Name: [Your Name]
Student ID: [Your ID]
Department: [Your Department]
University: [Your University Name]
📜 Disclaimer

This project is developed for educational purposes as part of a university Data Structures and Algorithms course. It is a simulation of an emergency patient management system and is not intended for actual medical or hospital use.