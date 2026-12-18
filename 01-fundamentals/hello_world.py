student_name = input("student name: ")
student_section = input("section: ")

grade_1 = input("Grade 1: ")
grade_2 = input("Grade 2: ")
grade_3 = input("Grade 3: ")
grade_4 = input("Grade 4: ")

grade_1_num = float(grade_1)
grade_2_num = float(grade_2)
grade_3_num = float(grade_3)
grade_4_num = float(grade_4)

average = (grade_1_num + grade_2_num + grade_3_num + grade_4_num) / 4

print("section: ", student_section)
print("student: ", student_name)
print("average: ", average)
