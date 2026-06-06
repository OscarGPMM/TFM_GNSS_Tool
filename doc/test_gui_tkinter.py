
from tkinter import *
from PIL import ImageTk, Image

root = Tk()
root.title('Learn to code GUI')
#Calculator

e = Entry(root, width=35, borderwidth=5)
e.grid(row=0, column=0, columnspan=3, padx=10, pady=10)


def button_click(number):
    current = e.get()
    e.delete(0, END)
    e.insert(0, str(current)+ str(number))
def button_clear():
    e.delete(0, END)
def button_add():
    first_number = e.get()
    global f_num
    global math
    math = "addition"
    f_num = int(first_number)
    e.delete(0, END)
def button_equal():
    second_number = e.get()
    e.delete(0, END)
    if math == "addition":
        e.insert(0, f_num +int(second_number))
    if math == "substraction":
        e.insert(0, f_num -int(second_number))
    if math == "multiplication":
        e.insert(0, f_num * int(second_number))
    if math == "division":
        e.insert(0, f_num/int(second_number))
def button_substract():
    first_number = e.get()
    global f_num
    global math
    math = "substraction"
    f_num = int(first_number)
    e.delete(0, END)
def button_multiply():
    first_number = e.get()
    global f_num
    global math
    math = "multiplication"
    f_num = int(first_number)
    e.delete(0, END)
def button_divide():
    first_number = e.get()
    global f_num
    global math
    math = "division"
    f_num = int(first_number)
    e.delete(0, END)
button_1 = Button(root, text="1", padx=40, pady=20, command=lambda: button_click(1))
button_2 = Button(root, text="2", padx=40, pady=20, command=lambda: button_click(2))
button_3 = Button(root, text="3", padx=40, pady=20, command=lambda: button_click(3))
button_4 = Button(root, text="4", padx=40, pady=20, command=lambda: button_click(4))
button_5 = Button(root, text="5", padx=40, pady=20, command=lambda: button_click(5))
button_6 = Button(root, text="6", padx=40, pady=20, command=lambda: button_click(6))
button_7 = Button(root, text="7", padx=40, pady=20, command=lambda: button_click(7))
button_8 = Button(root, text="8", padx=40, pady=20, command=lambda: button_click(8))
button_9 = Button(root, text="9", padx=40, pady=20, command=lambda: button_click(9))
button_0 = Button(root, text="0", padx=40, pady=20, command=lambda: button_click(0))
button_add = Button(root, text="+", padx=39, pady=20, command=button_add)
button_equal = Button(root, text="=", padx=90, pady=20, command=button_equal)
button_clear = Button(root, text="Clear", padx=79, pady=20, command=button_clear)

button_substract = Button(root, text="+", padx=39, pady=20, command=button_substract)
button_multiply = Button(root, text="*", padx=40, pady=20, command=button_multiply)
button_divide = Button(root, text="/", padx=40, pady=20, command=button_divide)

# put the buttoms on the screen
button_1.grid(row=3, column=0)
button_2.grid(row=3, column=1)
button_3.grid(row=3, column=2)

button_4.grid(row=2, column=0)
button_5.grid(row=2, column=1)
button_6.grid(row=2, column=2)

button_7.grid(row=1, column=0)
button_8.grid(row=1, column=1)
button_9.grid(row=1, column=2)

button_0.grid(row=4, column=0)
button_clear.grid(row=4, column=1, columnspan=2)
button_add.grid(row=5, column=0)
button_equal.grid(row=5, column=1, columnspan=2)

button_substract.grid(row=6,column=0)
button_multiply.grid(row=6,column=1)
button_divide.grid(row=6,column=2)

#Image directory

my_img1 = ImageTk.PhotoImage(Image.open("images/herror_vs_attenuation.png"))
my_img2 = ImageTk.PhotoImage(Image.open("images/Acurracy Height performance.png"))
my_img3 = ImageTk.PhotoImage(Image.open("images/Acurracy Latitude performance.png"))
my_img4 = ImageTk.PhotoImage(Image.open("images/snr_vs_attenuation.png"))

image_list = [my_img1, my_img2, my_img3, my_img4]

status = Label(root,text="Image 1 of " + str(len(image_list)), bd=1,relief=SUNKEN, anchor=E)
my_label = Label(image=my_img1)
my_label.grid(row=0, column=0, columnspan=3)


def forward(image_number):
    global my_label
    global button_forward
    global button_back

    my_label.grid_forget()
    my_label = Label(image=image_list[image_number - 1])
    button_forward = Button(root, text=">>", command=lambda: forward(image_number + 1))
    button_back = Button(root, text="<<", command=lambda: back(image_number - 1))

    my_label.grid(row=0, column=0, columnspan=3)
    button_back.grid(row=1, column=0)
    button_forward.grid(row=1, column=2)

    if image_number == 4:
        button_forward = Button(root,text=">>", state=DISABLED)
        button_forward.grid(row=1, column=2)
    status = Label(root, text="Image " + str(image_number) + " of " + str(len(image_list)),bd=1,relief=SUNKEN)
    status.grid(row=2, column=0, columnspan=3)


def back(image_number):
    global my_label
    global button_forward
    global button_back

    my_label.grid_forget()
    my_label = Label(image=image_list[image_number - 1])
    button_forward = Button(root, text=">>", command=lambda: forward(image_number + 1))
    button_back = Button(root, text="<<", command=lambda: back(image_number - 1))

    my_label.grid(row=0, column=0, columnspan=3)
    button_back.grid(row=1, column=0)
    button_forward.grid(row=1, column=2)

    if image_number == 1:
        button_back = Button(root,text="<<", state=DISABLED)
        button_back.grid(row=1, column=0)
    status = Label(root, text="Image " + str(image_number) + " of " + str(len(image_list)),bd=1,relief=SUNKEN)
    status.grid(row=2, column=0, columnspan=3)


button_back = Button(root, text="<<", command=back, state=DISABLED)
button_exit = Button(root, text="Exit program", command=root.quit)
button_forward = Button(root, text=">>", command=lambda: forward(2))

button_back.grid(row=1, column=0)
button_exit.grid(row=1, column=1)
button_forward.grid(row=1, column=2, pady=10)
status.grid(row=2,column=0, columnspan=3, sticky=W+E)

#Frame

frame = LabelFrame(root, text="This is my Frame...", padx=50, pady=50)
frame.pack(padx=10,pady=10)

b = Button(frame,text="Don´t Click Here")
b2 = Button(frame, text="...or here")

b.grid(row=0, column=0)
b2.grid(row=1,column=1)

#Radio Buttoms
r = IntVar()

Radiobutton(root,text="Option 1",variable=r,value=1).pack()
Radiobutton(root,text="Option 2",variable=r,value=2).pack()


root.mainloop()
