import qrcode
import qrcode.image.svg
from PIL import Image, ImageTk, ImageDraw
import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox
import os

# ---------------- FUNCIONES ---------------- #

def generar_qr_base(url):
    qr = qrcode.QRCode(
        version=None,
        box_size=10,
        border=4,
        error_correction=qrcode.constants.ERROR_CORRECT_H
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr

def aplicar_degradado(img, color1, color2):
    width, height = img.size
    base = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(base)

    for y in range(height):
        ratio = y / height
        r = int(int(color1[1:3], 16)*(1-ratio) + int(color2[1:3], 16)*ratio)
        g = int(int(color1[3:5], 16)*(1-ratio) + int(color2[3:5], 16)*ratio)
        b = int(int(color1[5:7], 16)*(1-ratio) + int(color2[5:7], 16)*ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    mask = img.convert("L")
    final = Image.composite(base, Image.new("RGB", img.size, fondo_color), mask)
    return final

def agregar_logo(qr_img):
    if not logo_path:
        return qr_img

    logo = Image.open(logo_path).convert("RGBA")

    size = qr_img.size[0] // 4
    logo = logo.resize((size, size))

    pos = (
        (qr_img.size[0] - size) // 2,
        (qr_img.size[1] - size) // 2
    )

    qr_img.paste(logo, pos, mask=logo)
    return qr_img

def actualizar_preview(*args):
    url = entry_url.get()
    if not url:
        return

    qr = generar_qr_base(url)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    if degradado_var.get():
        img = aplicar_degradado(img, color1, color2)
    else:
        img = qr.make_image(fill_color=color1, back_color=fondo_color).convert("RGB")

    img = agregar_logo(img)

    img_preview = img.resize((200, 200))
    img_tk = ImageTk.PhotoImage(img_preview)

    preview_label.config(image=img_tk)
    preview_label.image = img_tk

def exportar(formato):
    url = entry_url.get()
    if not url:
        messagebox.showerror("Error", "Ingresá un link")
        return

    file = filedialog.asksaveasfilename(defaultextension=f".{formato}")

    if not file:
        return

    if formato == "svg":
        factory = qrcode.image.svg.SvgImage
        img = qrcode.make(url, image_factory=factory)
        img.save(file)
        return

    qr = generar_qr_base(url)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    if degradado_var.get():
        img = aplicar_degradado(img, color1, color2)
    else:
        img = qr.make_image(fill_color=color1, back_color=fondo_color).convert("RGB")

    img = agregar_logo(img)
    img.save(file)

def elegir_color1():
    global color1
    color = colorchooser.askcolor()[1]
    if color:
        color1 = color
        actualizar_preview()

def elegir_color2():
    global color2
    color = colorchooser.askcolor()[1]
    if color:
        color2 = color
        actualizar_preview()

def elegir_fondo():
    global fondo_color
    color = colorchooser.askcolor()[1]
    if color:
        fondo_color = color
        actualizar_preview()

def elegir_logo():
    global logo_path
    logo_path = filedialog.askopenfilename(filetypes=[("Imagen", "*.png;*.jpg;*.jpeg")])
    actualizar_preview()

# ---------------- INTERFAZ ---------------- #

ventana = tk.Tk()
ventana.title("QR PRO Generator")
ventana.geometry("500x600")

color1 = "#000000"
color2 = "#ff0000"
fondo_color = "#ffffff"
logo_path = None

tk.Label(ventana, text="Link / URL").pack()
entry_url = tk.Entry(ventana, width=50)
entry_url.pack()
entry_url.bind("<KeyRelease>", actualizar_preview)

tk.Button(ventana, text="Color Principal", command=elegir_color1).pack(pady=5)
tk.Button(ventana, text="Color Secundario (Degradado)", command=elegir_color2).pack(pady=5)
tk.Button(ventana, text="Color Fondo", command=elegir_fondo).pack(pady=5)

degradado_var = tk.BooleanVar()
tk.Checkbutton(ventana, text="Usar Degradado", variable=degradado_var, command=actualizar_preview).pack()

tk.Button(ventana, text="Agregar Logo", command=elegir_logo).pack(pady=10)

preview_label = tk.Label(ventana)
preview_label.pack(pady=10)

tk.Button(ventana, text="Exportar PNG", command=lambda: exportar("png")).pack(pady=5)
tk.Button(ventana, text="Exportar JPG", command=lambda: exportar("jpg")).pack(pady=5)
tk.Button(ventana, text="Exportar SVG", command=lambda: exportar("svg")).pack(pady=5)

ventana.mainloop()
