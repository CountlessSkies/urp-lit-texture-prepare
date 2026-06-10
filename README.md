# URP Lit Texture Packer

Công cụ giao diện đồ họa (GUI) viết bằng Python (PySide6) giúp đóng gói và chuẩn bị texture PBR cho **Unity URP Lit Shader** một cách nhanh chóng và chính xác.

## Tính năng nổi bật

1. **ORM Map packing (Đóng gói map ORM)**:
   - Nhận diện ảnh ORM tiêu chuẩn (Red: AO, Green: Roughness, Blue: Metallic).
   - Tách kênh màu, tự động đảo ngược **Roughness** thành **Smoothness** (`255 - Roughness`).
   - Đóng gói thành bản đồ Metallic-Smoothness của Unity (Red: Metallic, Alpha: Smoothness).
   - Tách xuất map Occlusion riêng biệt (đọc kênh Green).

2. **Separate Channels packing (Đóng gói kênh riêng lẻ)**:
   - Cho phép nhập trực tiếp các map rời: Metallic, Roughness, Ambient Occlusion, Base Color (Albedo), và Opacity (Alpha).
   - Đóng gói chúng thành các tệp texture tương thích URP Lit chỉ với một cú click.

3. **Batch Folder packing (Quét thư mục hàng loạt)**:
   - Kéo thả cả thư mục chứa ảnh PBR vào công cụ.
   - Tự động nhận diện vai trò của ảnh dựa trên tên tệp (hỗ trợ các hậu tố phổ biến như `_metallic`, `_metalness`, `_roughness`, `_ao`, `_basecolor`, `_opacity`...).
   - Hiển thị danh sách tài nguyên phát hiện được dưới dạng bảng trực quan để kiểm tra trước khi chạy.
   - Xử lý đa luồng (QThread) giúp giao diện mượt mà không bị treo khi làm việc với ảnh lớn (4K/8K).

---

## Hướng dẫn cài đặt

Công cụ yêu cầu **Python 3.12** trở lên cài đặt trên hệ thống.

1. **Tạo môi trường ảo (Virtual Environment)**:
   ```powershell
   python -m venv .venv
   ```
2. **Kích hoạt môi trường ảo**:
   - Trên Windows (PowerShell):
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - Trên Windows (Command Prompt):
     ```cmd
     .\.venv\Scripts\activate.bat
     ```
3. **Cài đặt thư viện cần thiết**:
   ```powershell
   pip install -r requirements.txt
   ```

---

## Hướng dẫn khởi chạy

Sau khi đã kích hoạt môi trường ảo, chạy dòng lệnh dưới đây để mở giao diện:

```powershell
python app.py
```

---

## Hướng dẫn cấu hình trong Unity URP

Để hiển thị đúng tính chất vật liệu PBR, sau khi kéo các tệp texture xuất ra từ công cụ vào dự án Unity của bạn, hãy thiết lập như sau:

1. **Với tệp `_MetallicSmoothness.png`**:
   - Chọn ảnh trong cửa sổ Project.
   - Tại cửa sổ Inspector, **BỎ TÍCH** mục **sRGB (Color Texture)** (do đây là dữ liệu vật lý, không phải màu sắc hiển thị).
   - Nhấn **Apply**.
   - Kéo ảnh vào ô **Metallic Map** của vật liệu URP Lit. Đảm bảo mục **Source** bên cạnh được thiết lập là **Metallic Alpha**.

2. **Với tệp `_Occlusion.png`**:
   - **BỎ TÍCH** mục **sRGB (Color Texture)**.
   - Nhấn **Apply**.
   - Kéo ảnh vào ô **Occlusion Map** của vật liệu.

3. **Với tệp `_BaseMap.png` (nếu dùng độ trong suốt/transparency)**:
   - Giữ nguyên tích chọn **sRGB (Color Texture)** (vì đây là map màu Albedo).
   - Nhấn **Apply**.
   - Thiết lập Material Surface Type thành **Transparent** nếu muốn hiển thị độ trong suốt của kênh Alpha.
