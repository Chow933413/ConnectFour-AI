import tkinter as tk

from gui import ConnectFourGUI


def main():

    root = tk.Tk()

    app = ConnectFourGUI(root)

    root.mainloop()


if __name__ == "__main__":

    main()