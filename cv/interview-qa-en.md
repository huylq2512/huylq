# Interview Q&A (English, simple) - Luu Quang Huy

Tips: speak slowly. Short sentences are fine. If you do not know something, say it honestly:
"I have not done this in real work, but I understand the idea." Do not add facts that are not in your CV.

---

## A. Introduction

**1. Please introduce yourself.**
My name is Huy. I am a software engineer with more than 4 years of experience. I mainly work with Odoo and Python. I build and customize ERP systems, and I also write Python tools for data, reports and monitoring. Now I am also a Team Lead of a small team.

**2. Why did you choose software engineering?**
I like solving problems with code. I like to see a task that took people a long time become automatic.

**3. What are your strengths?**
I learn fast, I like automation, and I can work with business people to understand what they need. I also have experience leading a small team.

**4. What is your weakness?**
My English is basic, so I speak slowly. I am improving it every day by reading documents and practicing. For hardware, I only have experience with simulated equipment, not real machines yet.

**5. Where do you see yourself in 3 years?**
I want to be a stronger engineer with good technical depth. I also want to keep growing as a team lead and work on projects that help real production.

**6. Why do you want this job?**
I want to use my Python and automation skills on real products. I also want to learn more about manufacturing test and data.

**7. What do you do outside of work?**
(Answer with your real hobbies. Example: I read about technology and I practice small Python projects.)

---

## B. Experience overview

**8. Tell me about your current job.**
I work at Bac Ha company as an Odoo developer and Team Lead since March 2026. I work on the AVB project (sales and accounting) and the Corp project (B2B sales with Salesforce). I also built a test program for a client and some Python tools.

**9. What did you do at Mate JSC?**
I worked there from August 2023 to March 2026. I developed projects like Tan Phat ERP, E-Contract and E-learning. I worked with BAs, customized modules, built OWL screens, connected APIs, tested, and supported operations.

**10. What did you do at Viindoo?**
I upgraded the product from Odoo 14 to 15, improved performance, and changed features to fit business needs. I also helped with deployment to Staging and Production.

**11. Which project are you most proud of?**
I am proud of two. The first is Tan Phat ERP, where I was Team Lead for 11 months with a team of 6. The second is the test program for electronic control boards, because I learned a new area: manufacturing test.

**12. What is your experience as a Team Lead?**
I led a small team in Tan Phat ERP and in the Corp project. I got requirements from the PM, planned and assigned tasks, and reviewed solutions and code.

**13. How do you manage tasks in a team?**
I split work into small tasks and give each person clear work. I check progress often and review code. I also built a bot that alerts the team about tasks close to the deadline.

**14. How do you handle a team member who is late or has a problem?**
I talk to the person first to understand the reason. Then I help or change the plan. I keep the PM informed early, not at the last minute.

---

## C. Test program project (ECB-100)

**15. Tell me about the electronic control board test project.**
It is a test program for a new electronic control board called ECB-100. I built it remotely for a client in Python. It covers the Test Specification, Test Station, Test Sequence, reports, GR&R and PVT checks.

**16. Why did you build it remotely, and with simulated equipment?**
I did not have the real equipment. So I wrote the logic first and tested it with simulated boards and instruments. Then I handed it to the client's IT team to deploy on the real station.

**17. What does "simulated" mean in your project?**
The boards and the measurement values are created by code, with random noise and a small defect rate. The logic, statistics and reports are real code. Only the hardware part is simulated.

**18. How can the client use real equipment?**
Each instrument has a common interface. The client's team writes a driver for the real device, for example with PyVISA, and the rest of the program stays the same.

**19. What is a Test Specification?**
It is a document that says what to test, where to measure, and what the PASS/FAIL limits are. In my project it is a config file with 8 test items.

**20. What is a Test Item and a Test Point?**
A test item is one thing we check, for example a voltage or a frequency. A test point is the exact place on the board where we measure it.

**21. What are LSL and USL?**
LSL is the lowest value that is still good. USL is the highest value that is still good. Some items have only one limit. For example, ripple has only an upper limit.

**22. What is a Test Station?**
It is the set of equipment that tests the board: a DMM, a frequency counter, an oscilloscope, and a fixture (jig) that holds the board and touches the test points.

**23. What does your Test Station code do?**
It has a driver class for each instrument and for the fixture. The fixture can check contact and simulate clamping error, because in real life the board is never seated exactly the same way.

**24. What is a Test Sequence?**
It is the order of tests, with their limits and parameters. My program runs each item, compares it with the limits, and decides PASS or FAIL for the unit.

**25. What happens when a test fails because of bad contact?**
The sequence retries automatically. If it still fails, it marks the result and writes a debug log so people can find the cause.

**26. What are Test Limits and Test Parameters?**
Limits are the PASS/FAIL values. Parameters are the settings for the measurement, for example range, sample count or wait time.

**27. Why do you write debug logs?**
When something fails, the log shows what happened and when. It makes troubleshooting faster.

**28. How do you report the results?**
The program uses Python and openpyxl to create an Excel report with sheets: Summary, Cpk, Failure Pareto (with a chart), GR&R and raw data.

**29. What is a Pareto chart and why do you use it?**
It shows failure types from the most common to the least common. We fix the biggest failure first, because it gives the biggest improvement.

---

## D. Statistics and PVT

**30. What is Cpk?**
Cpk shows if a process is good enough for the limits. It is the smaller of (USL - mean) / 3 sigma and (mean - LSL) / 3 sigma. In my project the target is Cpk of at least 1.33.

**31. What is FPY?**
First Pass Yield. It is the percent of units that pass all items on the first run. My PVT target is at least 95%.

**32. What is UPH?**
Units Per Hour. I calculate it as 3600 divided by the average cycle time of one station. My target is at least 90.

**33. What is PVT?**
Production Validation Test. It checks that the process is ready for mass production. In my project, PVT passes if FPY is 95% or more, Cpk is 1.33 or more for every item, no item has GR&R above 30%, and UPH is 90 or more.

**34. What is GR&R?**
Gauge Repeatability and Reproducibility. It checks if the measurement system is reliable. Repeatability is the variation when the same person measures the same board again. Reproducibility is the variation between different people.

**35. How did you do the GR&R study?**
I used 10 boards, 3 operators and 3 repeats for every item. I used the ANOVA method with the operator-part interaction.

**36. How do you read the GR&R result?**
%GRR is the share of measurement variation in the total variation. Up to 10% is good. From 10% to 30% is conditional. Above 30% is not acceptable. I also check ndc, which should be 5 or more.

**37. What did you find in the GR&R study?**
The 3V3 ripple item was at the conditional level, about 14.7%. I suggested more averaging, a shorter probe ground lead, and checking the pogo-pin seating.

**38. Why is the result different when you change the seed?**
The data is random. A few real defects or one big outlier can pull Cpk down, so the result changes a little between runs.

**39. Did you write a GR&R tool?**
Yes. The tool reads a CSV file with part, operator and value (and item), then prints %GRR, %tolerance, ndc and the verdict for each item. Run it with `python -m npi_test grr --input data.csv`.

**40. How did you test your code?**
I wrote unit tests for limits, Cpk, FPY, UPH, Pareto, GR&R, the sequence, and the contact retry. All 9 tests pass.

**41. What would you improve in this project?**
First, real instrument drivers after the client gives the equipment. Second, a simple UI for the operator. Third, saving results in a database, not only in CSV files.

**42. What happened after you handed it over to the client's IT team?**
(Answer honestly. Example: I handed over the code and the documents. The deployment was done by the client's IT team, so I do not know the final results.)

---

## E. Python tools

**43. Tell me about the data processing CLI tool.**
Every day, people had to collect and compare data from 15–20 files (Excel, CSV, JSON) by hand. I built a Python CLI tool with Pandas and Regex. It cleans the data, removes duplicates, compares sources, and exports an Excel report. The time dropped from over 1 hour to under 30 seconds.

**44. How did you clean the data?**
I used Pandas and Regex to fix dates, phone numbers and transaction IDs. I removed duplicate rows and moved bad rows to a separate place.

**45. Tell me about the monitoring bot.**
The team checked logs and task progress on many platforms, so problems were found late. I built a Python service on a Linux server with Cronjob. It checks logs, services/APIs and Redmine tasks, and sends alerts through Webhooks and Telegram. The team found incidents 50% sooner.

**46. How does your bot decide which alerts matter?**
I made a priority filter. It flags unusual errors, stuck code reviews and tasks close to their deadline.

---

## F. Odoo and general technical

**47. What is Odoo and what do you do with it?**
Odoo is an open-source ERP system. I customize modules, build screens with OWL, connect APIs, and upgrade versions. I have worked with versions 15.0 to 19.0.

**48. Tell me about the Salesforce integration.**
In the Corp project I built an API between Odoo and Salesforce. It maps data, syncs customer and business data, and logs errors.

**49. Tell me about the E-Contract project.**
It is a contract and e-signing solution on Odoo. It supports PDF, DOCX, XML and USB Token signing. I built OWL components with drag-and-drop to set signature positions, and the USB Token plugin and XML signing. (Say only the parts you really worked on.)

**50. How do you debug a problem?**
I read the error and the log first. Then I find the smallest case that shows the problem, check the data, and test one change at a time.

**51. How do you make sure your code is good?**
I write clear code, test it, and ask for code review. For Python projects I also write unit tests.

**52. Do you have questions for us?**
Yes. What does the team do every day? What technologies do you use? What will I work on in the first three months?

---

## Useful sentences

- "Sorry, can you say that again, please?"
- "Let me think for a moment."
- "I do not have real experience with this, but I understand the idea."
- "In my project, I did it like this..."
- "I am not sure, but I think..."
