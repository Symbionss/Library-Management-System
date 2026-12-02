from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import date

app = Flask(__name__)
CORS(app)

# Penyimpanan In-Memory (Tanpa Database)
users = [
    {"username": "alexa", "email": "alexa@telkom.ac.id", "password": "123"}
]

buku = [
    {"id_buku": 1, "judul": "Algoritma & Struktur Data", "penulis": "Thomas H. Cormen", "kategori": "Informatika", "stok": 4, "rating": 4.8, "color": "#C82333"},
    {"id_buku": 2, "judul": "Hairy Potter and the Garden Gnome", "penulis": "JK Rooling", "kategori": "Fiksi", "stok": 3, "rating": 4.6, "color": "#218838"},
    {"id_buku": 3, "judul": "The Jakarta Method", "penulis": "Stuart Russell", "kategori": "Sejarah", "stok": 2, "rating": 4.7, "color": "#1D4ED8"},
    {"id_buku": 4, "judul": "Hujan", "penulis": "Tere Liye", "kategori": "Novel", "stok": 5, "rating": 4.8, "color": "#B91C1C"},
    {"id_buku": 5, "judul": "English for dummies", "penulis": "BD Widiyatmoko", "kategori": "Bahasa", "stok": 3, "rating": 4.6, "color": "#0F766E"},
    {"id_buku": 6, "judul": "Kecerdasan Buatan", "penulis": "Stuart Russell", "kategori": "Informatika", "stok": 2, "rating": 4.7, "color": "#1E40AF"}
]

anggota = [
    {"id_anggota": 1, "nama": "Alexa Putri", "email": "alexa@telkom.ac.id", "no_telepon": "081234567890"},
    {"id_anggota": 2, "nama": "Budi Santoso", "email": "budi@mail.com", "no_telepon": "081298765432"}
]

peminjaman = [
    {"id_peminjaman": 1, "id_buku": 1, "id_anggota": 1, "tgl_pinjam": "2026-11-25", "tgl_kembali": None, "status": "Dipinjam"}
]

# --- ENDPOINT AUTENTIKASI (Sign In & Sign Up) ---
@app.route('/auth/signin', methods=['POST'])
def signin():
    data = request.json
    user = next((u for u in users if u["username"] == data.get("username") and u["password"] == data.get("password")), None)
    if user:
        return jsonify({"message": "Login berhasil", "username": user["username"]}), 200
    return jsonify({"error": "Username atau password salah"}), 401

@app.route('/auth/signup', methods=['POST'])
def signup():
    data = request.json
    if any(u["username"] == data.get("username") for u in users):
        return jsonify({"error": "Username sudah terdaftar"}), 400
    users.append({"username": data["username"], "email": data["email"], "password": data["password"]})
    return jsonify({"message": "Registrasi berhasil"}), 201

# --- CRUD ENTITAS BUKU ---
@app.route('/buku', methods=['GET'])
def get_buku():
    keyword = request.args.get('q', '').lower()
    if keyword:
        filtered = [b for b in buku if keyword in b['judul'].lower() or keyword in b['penulis'].lower() or keyword in b['kategori'].lower()]
        return jsonify(filtered), 200
    return jsonify(buku), 200

@app.route('/buku', methods=['POST'])
def create_buku():
    data = request.json
    new_id = max([b["id_buku"] for b in buku], default=0) + 1
    new_book = {
        "id_buku": new_id,
        "judul": data["judul"],
        "penulis": data["penulis"],
        "kategori": data["kategori"],
        "stok": int(data["stok"]),
        "rating": 4.5,
        "color": "#ED1D25"
    }
    buku.append(new_book)
    return jsonify(new_book), 201

@app.route('/buku/<int:id_buku>', methods=['PUT'])
def update_buku(id_buku):
    data = request.json
    book = next((b for b in buku if b["id_buku"] == id_buku), None)
    if not book:
        return jsonify({"error": "Buku tidak ditemukan"}), 404
    book.update({
        "judul": data.get("judul", book["judul"]),
        "penulis": data.get("penulis", book["penulis"]),
        "kategori": data.get("kategori", book["kategori"]),
        "stok": int(data.get("stok", book["stok"]))
    })
    return jsonify(book), 200

@app.route('/buku/<int:id_buku>', methods=['DELETE'])
def delete_buku(id_buku):
    global buku
    buku = [b for b in buku if b["id_buku"] != id_buku]
    return jsonify({"message": "Buku dihapus"}), 200

# --- CRUD ENTITAS ANGGOTA ---
@app.route('/anggota', methods=['GET'])
def get_anggota():
    return jsonify(anggota), 200

@app.route('/anggota', methods=['POST'])
def create_anggota():
    data = request.json
    new_id = max([a["id_anggota"] for a in anggota], default=0) + 1
    new_member = {
        "id_anggota": new_id,
        "nama": data["nama"],
        "email": data["email"],
        "no_telepon": data["no_telepon"]
    }
    anggota.append(new_member)
    return jsonify(new_member), 201

@app.route('/anggota/<int:id_anggota>', methods=['DELETE'])
def delete_anggota(id_anggota):
    global anggota
    anggota = [a for a in anggota if a["id_anggota"] != id_anggota]
    return jsonify({"message": "Anggota dihapus"}), 200

# --- CRUD & RELASI PEMINJAMAN / PENGEMBALIAN ---
@app.route('/peminjaman', methods=['GET'])
def get_peminjaman():
    result = []
    for p in peminjaman:
        b = next((x for x in buku if x["id_buku"] == p["id_buku"]), {})
        a = next((x for x in anggota if x["id_anggota"] == p["id_anggota"]), {})
        result.append({
            **p,
            "judul_buku": b.get("judul", "Tidak diketahui"),
            "nama_anggota": a.get("nama", "Tidak diketahui")
        })
    return jsonify(result), 200

@app.route('/peminjaman', methods=['POST'])
def create_peminjaman():
    data = request.json
    book = next((b for b in buku if b["id_buku"] == int(data["id_buku"])), None)
    member = next((a for a in anggota if a["id_anggota"] == int(data["id_anggota"])), None)
    if not book or not member:
        return jsonify({"error": "Buku atau Anggota tidak valid"}), 400
    if book["stok"] <= 0:
        return jsonify({"error": "Stok buku habis"}), 400

    book["stok"] -= 1
    new_id = max([p["id_peminjaman"] for p in peminjaman], default=0) + 1
    record = {
        "id_peminjaman": new_id,
        "id_buku": book["id_buku"],
        "id_anggota": member["id_anggota"],
        "tgl_pinjam": str(date.today()),
        "tgl_kembali": None,
        "status": "Dipinjam"
    }
    peminjaman.append(record)
    return jsonify(record), 201

@app.route('/peminjaman/<int:id_peminjaman>/kembali', methods=['PUT'])
def kembalikan_buku(id_peminjaman):
    record = next((p for p in peminjaman if p["id_peminjaman"] == id_peminjaman), None)
    if not record or record["status"] == "Dikembalikan":
        return jsonify({"error": "Data peminjaman tidak valid"}), 400

    record["status"] = "Dikembalikan"
    record["tgl_kembali"] = str(date.today())
    book = next((b for b in buku if b["id_buku"] == record["id_buku"]), None)
    if book:
        book["stok"] += 1
    return jsonify(record), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)