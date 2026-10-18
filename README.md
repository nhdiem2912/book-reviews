# SDT Đà Nẵng — Backend

Backend cho hệ thống du lịch thông minh Đà Nẵng, phục vụ
gợi ý điểm đến, lập lịch trình và hướng dẫn theo ngữ cảnh.

## 1. Công nghệ đề xuất

- Python + FastAPI: xây dựng API.
- PostgreSQL: lưu dữ liệu.
- SQLAlchemy + Alembic: quản lý dữ liệu và phiên bản cấu trúc CSDL.
- Pytest: kiểm thử thuật toán và API.
- Ứng dụng mobile: lấy GPS, kiểm tra đến gần điểm và phát thông báo.

## 2. Trạng thái

Dự án đang ở giai đoạn thiết kế.

- Đã có giao diện mẫu Khám phá Đà Nẵng.
- Chưa triển khai backend FastAPI.
- Chưa tạo 16 bảng dữ liệu.
- Chưa kết nối giao diện với API.
- Chưa có kết quả thử nghiệm thực tế.

Nguồn database TeleportHQ đã tạo không đồng nghĩa đã có
máy chủ PostgreSQL cho backend này.

## 3. Các thuật toán

### PSA — Place Suggestion Algorithm

Đầu vào:
- Vị trí xuất phát.
- Lọc điểm nổi tiếng, khuyến mãi, danh mục.
- Bán kính tìm kiếm.

Xử lý:
1. Nếu chọn nổi tiếng, chỉ lấy điểm có rating từ 4,6.
2. Nếu chọn khuyến mãi, kiểm tra khuyến mãi còn hiệu lực.
3. Lọc danh mục.
4. Lọc khoảng cách Haversine trong bán kính.
5. Xếp hạng rating giảm dần.

Điểm chưa có rating không đáp ứng bộ lọc nổi tiếng;
trong danh sách thông thường được xếp sau điểm có rating.

Độ phức tạp: O(n log n).

### TPA — Travel Planning Algorithm

Đầu vào:
- Danh sách điểm đến đã chọn.
- Vị trí xuất phát.
- Tốc độ trung bình.
- Thời gian tham quan cố định mỗi điểm.

Đầu ra:
- Thứ tự điểm đến.
- Tổng khoảng cách.
- Thời gian di chuyển, tham quan và tổng thời gian.
- Phương pháp tối ưu đã sử dụng.

Phương án:
- Tối đa 8 điểm: duyệt toàn bộ hoán vị.
- Trên 8 điểm: khởi tạo tuyến bằng nearest-neighbor,
  sau đó cải thiện bằng 2-opt.

Brute-force bảo đảm tối ưu đối với mô hình đã chọn.
Heuristic không bảo đảm tối ưu tuyệt đối.

Lộ trình không quay về điểm xuất phát.
Khoảng cách Haversine không phải khoảng cách đường bộ.

Độ phức tạp brute-force: O(M! × M).

### CGA — Context-based Guide Algorithm

Ứng dụng mobile:
1. Lấy GPS theo chu kỳ.
2. Kiểm tra khoảng cách tới điểm tiếp theo.
3. Khi đủ điều kiện đến gần, thông báo một lần.
4. Chuyển mục tiêu sang điểm tiếp theo.
5. Kết thúc sau điểm cuối.

Ngưỡng khoảng cách mặc định: 10 mét.
Cần xét độ chính xác GPS để hạn chế thông báo sai.

Backend lưu phiên hướng dẫn và sự kiện;
không trực tiếp đọc GPS hoặc phát thông báo trên điện thoại.

## 4. Cơ sở dữ liệu

### Dữ liệu du lịch
- categories
- places
- promotions
- services
- place_services

### Phiên du khách và PSA
- visitor_sessions
- suggestion_runs
- suggestion_results
- relevance_feedback

### TPA
- itineraries
- itinerary_stops

### CGA và quyền riêng tư
- guide_sessions
- guide_events
- gps_consents
- gps_samples

### Thử nghiệm
- experiment_runs

Mỗi bảng có mã định danh và thời điểm tạo.
Các quan hệ cần khóa ngoại.

Quy ước:
- Tọa độ: độ thập phân.
- Khoảng cách: mét.
- Thời gian: giây.
- Thời gian xử lý: mili giây.
- Tốc độ đầu vào: km/h.

## 5. API dự kiến

| Phương thức | Đường dẫn | Chức năng |
|---|---|---|
| GET | /api/v1/categories | Danh mục |
| GET | /api/v1/places | Tìm và lọc điểm đến |
| GET | /api/v1/places/{id} | Chi tiết điểm đến |
| POST | /api/v1/suggestions | Chạy PSA |
| POST | /api/v1/itineraries | Chạy TPA, lưu lịch trình |
| GET | /api/v1/itineraries/{id} | Xem lịch trình |
| POST | /api/v1/guide-sessions | Bắt đầu hướng dẫn |
| POST | /api/v1/guide-sessions/{id}/events | Ghi sự kiện |
| POST | /api/v1/gps-consents | Ghi nhận đồng ý |
| POST | /api/v1/gps-consents/{id}/revoke | Rút đồng ý |
| POST | /api/v1/gps-samples | Nhận mẫu GPS |
| DELETE | /api/v1/visitor-sessions/{id}/gps | Yêu cầu xóa GPS |

Đây là hợp đồng API dự kiến, chưa phải endpoint đang chạy.

## 6. Quyền riêng tư GPS

- Mặc định không lưu lịch sử GPS.
- Chỉ lưu khi có sự đồng ý hợp lệ.
- Lưu lịch sử tối đa 30 ngày.
- Cho phép rút đồng ý và yêu cầu xóa sớm.
- Backend phải kiểm tra quyền trước mỗi lần ghi mẫu.
- Cần tác vụ định kỳ xóa dữ liệu hết hạn.
- Không ghi tọa độ hoặc khóa truy cập vào nhật ký công khai.

Không lưu lịch sử GPS không có nghĩa là không xử lý vị trí:
PSA và TPA vẫn cần vị trí xuất phát theo chức năng.

Phiên ẩn danh không thay thế cơ chế xác thực truy cập.
Trước khi dùng thật, cần bảo vệ quyền sở hữu lịch trình,
GPS và các API quản trị.

## 7. Dữ liệu thử nghiệm

Chuẩn bị 30–50 điểm đến Đà Nẵng.

Mỗi điểm cần:
- Tên, mô tả, danh mục.
- Địa chỉ và tọa độ đã xác minh.
- Rating kèm nguồn và thời điểm xác minh, nếu có.
- Ảnh có quyền sử dụng.
- Dịch vụ và khuyến mãi đã kiểm chứng.

Không tự tạo rating, tọa độ hoặc kết quả đo.
Ghi phiên bản bộ dữ liệu cho từng đợt thử nghiệm.

## 8. Đánh giá

### PSA
- Precision@K từ đánh giá mức phù hợp.
- Recall@K khi có tập điểm phù hợp đối chiếu đầy đủ.
- Thời gian phản hồi p50 và p95.

### TPA
- Tổng khoảng cách và thời gian xử lý.
- So sánh heuristic với brute-force trên cùng tập nhỏ.
- Tỷ lệ chênh lệch so với nghiệm tối ưu.
- Tách biệt đánh giá Haversine với định tuyến đường bộ.

### CGA
- Tỷ lệ phát hiện đến điểm.
- Số thông báo sai hoặc trùng.
- Độ trễ thông báo.
- Ảnh hưởng của sai số GPS và chu kỳ kiểm tra.

## 9. So sánh hệ thống

So sánh SDT với USToT, Smart Tourist, Visit Korea và STSC
theo các tiêu chí:

- Gợi ý theo sở thích.
- Lọc theo vị trí.
- Tối ưu thứ tự tham quan.
- Hướng dẫn theo GPS.
- Bản đồ thực.
- Hỗ trợ đa nền tảng.
- Quyền riêng tư.
- Bằng chứng đánh giá thực nghiệm.

Chỉ đánh dấu tính năng khi có nguồn xác minh.
Chưa đủ thông tin thì ghi “Chưa xác minh”.

## 10. Lộ trình triển khai

1. Khởi tạo FastAPI và PostgreSQL.
2. Tạo cấu trúc dữ liệu và migration.
3. Nhập bộ điểm đến đã xác minh.
4. Triển khai, kiểm thử PSA.
5. Triển khai, kiểm thử TPA.
6. Tích hợp CGA trên ứng dụng mobile.
7. Thực hiện đồng ý, phân quyền và xóa GPS.
8. Kết nối giao diện với API.
9. Chạy thử nghiệm và lập báo cáo.

## 11. Bảo mật

- Không đưa file .env hoặc mật khẩu lên Git.
- Không để API sửa dữ liệu mở công khai.
- Kiểm tra đầu vào và giới hạn số điểm chạy TPA.
- Giới hạn tần suất yêu cầu.
- Bảo vệ API GPS và kết quả nghiên cứu.
- Cấu hình HTTPS và sao lưu trước khi vận hành.
