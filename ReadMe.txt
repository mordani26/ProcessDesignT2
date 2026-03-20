Processor Design - Task 2
Daniel Moreno



Description:
This program takes a truth table as input and converts it into a Boolean expression. It can generate both SOP (Sum of Products) and POS (Product of Sums) forms. The program then simplifies the expression and verifies that the result matches the original truth table.



How to Run:

1. Make sure Python is installed on your system.

2. Open a terminal in the folder where the file is located.

3. Run the program using:

   python ProcessTask2.py n

   where n is the number of input variables (n ≥ 2)

   Example:
   python ProcessTask2.py 3



How to Use:

1. The program will ask you to enter the truth table.

2. Enter exactly 2^n rows.

3. Each row must be in this format:

   input_bits output

   Example:
   010 1

4. After entering all rows, choose:

   SOP  → for Sum of Products
   POS  → for Product of Sums



Program Output:

The program will display:

* The truth table
* The list of minterms or maxterms
* The canonical Boolean equation
* The simplified Boolean expression
* Validation result (PASS or FAIL)



Notes:

* The program checks that all input combinations are valid and not repeated.
* The simplified result is verified against the original truth table.
* K-map grouping is handled internally through implicant combination logic.

---

Example:

Input:
n = 2

00 0
01 1
10 1
11 1

Output:
Simplified: A + B
Validation: PASS

---

End of README
