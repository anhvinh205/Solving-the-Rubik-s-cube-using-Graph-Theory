# So sánh BFS, IDDFS và tìm kiếm hai chiều

**Đã hoàn thành theo quy tắc dừng ở lần hết thời gian đầu tiên của từng thuật toán.** Trong 1.500 lượt dự kiến, chương trình đã thử 1.102 lượt, tìm được 1.100 lời giải tối ưu và ghi 2 lượt hết thời gian. 398 lượt còn lại chưa chạy.

Bản đo độc lập ngày 14/12/2026 trên nhánh `vinh-t19-verify`, mã nguồn gốc `5fa0fef1ff8e0e05e14c13a3e7910885f381318b`. Thư mục lần đo là `search_benchmarks/20261214_172217_956725`. Mã chạy có thay đổi cục bộ so với commit gốc. Có thể đối chiếu với `runner_changes.patch`, `source_hashes.json` và các tệp Python đi kèm.

## Kết quả chính

Trên cùng 50 lượt xáo dài 6 bước, thời gian trung vị của BFS là **28,926 giây**, IDDFS **15,369 giây** và tìm kiếm hai chiều **0,034 giây**. Tại độ dài này, BFS mở rộng trung vị 279.115,5 nút, IDDFS 302.361 nút và tìm kiếm hai chiều 422,5 nút. Giá trị có phần thập phân do lấy trung bình hai quan sát giữa trong 50 lượt.

IDDFS có đỉnh bộ nhớ Python thấp nhất tại độ dài 6. Tìm kiếm hai chiều giải đủ cả 50 lượt ở từng độ dài 1–10, với trung vị 7,582 giây ở độ dài 10. Các con số phản ánh phiên bản chương trình và máy đo này.

| Thuật toán | Đã thử | Giải hợp lệ | Hết thời gian | Chưa chạy | Độ dài lớn nhất giải đủ 50 lượt |
|---|---:|---:|---:|---:|---:|
| BFS | 301 | 300 | 1 | 199 | 6 |
| IDDFS | 301 | 300 | 1 | 199 | 6 |
| Hai chiều | 500 | 500 | 0 | 0 | 10 |
| **Tổng** | **1.102** | **1.100** | **2** | **398** | |

BFS và IDDFS đều chạm giới hạn 120 giây ở độ dài 7, trial 0, với chuỗi `B2 U' B2 L2 B2 R2 D'`. Tìm kiếm hai chiều giải đúng mẫu này trong 0,151229 giây với 7 bước. Có 49 lượt còn lại ở độ dài 7 và 150 lượt ở độ dài 8–10 chưa được thử cho mỗi thuật toán đã dừng. Một lần hết giờ chưa đủ để ước lượng tỷ lệ thành công của cả độ dài 7.

## Thời gian trung vị theo độ dài xáo

Đơn vị là mili giây. Mỗi ô có số liệu gồm 50 lượt thành công. Dấu — biểu thị không có lần giải thành công để tính trung vị. Dùng `coverage.csv` để phân biệt hết thời gian với chưa thử.

| Độ dài | BFS | IDDFS | Hai chiều |
|---:|---:|---:|---:|
| 1 | 0,0710 | 0,0860 | 0,0875 |
| 2 | 0,7025 | 0,6220 | 0,1885 |
| 3 | 9,6115 | 6,8425 | 0,9260 |
| 4 | 124,2315 | 85,0020 | 2,2300 |
| 5 | 2.291,2680 | 1.346,4435 | 11,8780 |
| 6 | 28.926,0775 | 15.368,5840 | 34,0680 |
| 7 | — | — | 220,6760 |
| 8 | — | — | 576,8950 |
| 9 | — | — | 2.882,4335 |
| 10 | — | — | 7.582,1845 |

## Trung vị đỉnh bộ nhớ Python

Đơn vị là KiB. Trường `peak_memory_kb` được tính bằng số byte cấp phát do `tracemalloc` theo dõi chia 1.024. Số liệu này chỉ phản ánh các cấp phát được theo dõi trong quá trình giải. Không dùng cột này để ước tính trực tiếp tổng RAM của tiến trình hoặc của hệ điều hành.

| Độ dài | BFS | IDDFS | Hai chiều |
|---:|---:|---:|---:|
| 1 | 1,530 | 1,190 | 1,700 |
| 2 | 24,340 | 1,710 | 5,070 |
| 3 | 359,265 | 2,320 | 29,410 |
| 4 | 3.730,705 | 3,020 | 73,300 |
| 5 | 56.911,765 | 3,690 | 381,990 |
| 6 | 710.692,695 | 4,330 | 1.046,970 |
| 7 | — | — | 6.101,020 |
| 8 | — | — | 14.919,490 |
| 9 | — | — | 64.963,550 |
| 10 | — | — | 165.643,390 |

## Phương pháp và giới hạn

- Máy đo dùng Intel Core i5-1340P, RAM 15,69 GiB, Windows 11 Home (build 26300) và Python 3.11.9. Windows được xác định bằng CIM. Chuỗi phiên bản kỹ thuật do Python trả về là `Windows-10-10.0.26300-SP0`.
- Chạy lần lượt BFS, IDDFS, tìm kiếm hai chiều từ 17:22:29 đến 18:24:49 giờ UTC+7. Thời gian đo chính khoảng 62 phút 19 giây, tính từ mốc mili giây trong `timeline.txt`.
- Seed 2026, 50 lượt cho mỗi độ dài 1–10. Mỗi phép xoay mặt 90° hoặc 180° tính là một bước. Ba thuật toán nhận cùng chuỗi xáo tại mỗi cặp độ dài và trial. Duyệt từ đầu dãy seed con để chạy riêng độ dài 5–10 vẫn giữ đúng 300 mẫu khi số trial không đổi.
- 500 lượt đầu vào cho 459 trạng thái riêng biệt. Ở độ dài 1, 2, 3 có lần lượt 16, 44, 49 trạng thái khác nhau trong 50 lượt. Giữ các lượt lặp trong phân tích theo thiết kế. Độ dài xáo chỉ là cận trên của khoảng cách tối ưu. Có 5 lượt trong 500 lượt hai chiều có lời giải ngắn hơn độ dài xáo.
- `time_sec` dùng đồng hồ `perf_counter` khi chạy solver với `tracemalloc` bật. Giới hạn 120 giây áp dụng cho thời gian tiến trình cha chờ tiến trình con. Giá trị 120 ở hai dòng timeout là giới hạn chờ. Các dòng này không tham gia tính trung vị.
- So sánh trực tiếp hiệu suất cả ba thuật toán trên 300 lượt chung ở độ dài 1–6. Trên khoảng 7–10, chỉ có tìm kiếm hai chiều có đủ 50 lượt giải mỗi độ dài. Không ngoại suy tỷ lệ thành công từ những lượt chưa chạy.

Sau khi đo, các tệp chương trình và thư mục kết quả được đổi tên theo chức năng. `source_hashes_at_measurement.json` lưu nguyên tên và mã băm tại thời điểm đo. `source_hashes.json` dùng để kiểm tra phiên bản đã đổi tên. Các tệp log vẫn ghi đường dẫn ban đầu.

## Kiểm chứng và đối chiếu

1. Bản gốc qua 259 kiểm thử. Sau khi thêm kiểm thử cho bộ chạy thí nghiệm, 270/270 đạt. Phần chạy thử gồm 27 lượt được kiểm tra và tách khỏi kết quả chính.
2. Hệ thống kiểm tra số lượng, thứ tự, seed, chuỗi xáo, trạng thái, số liệu và sự nhất quán giữa CSV thô, JSONL, CSV tổng và bảng độ phủ. Cả 1.100 chuỗi lời giải được áp dụng lại trên trạng thái đầu vào và đưa về khối hoàn chỉnh.
3. Kiểm tra tối ưu độc lập với các solver, dùng chung mô hình khối Rubik. BFS đầy đủ trên 18 phép xoay xác định 621.649 trạng thái cách đích tối đa 5 bước. Với lời giải dài L lớn hơn 5, nếu có đường ngắn hơn thì từ đầu vào sẽ chạm tập này sau tối đa L − 6 bước. Duyệt đủ phạm vi trên loại trừ mọi lời giải ngắn hơn. Tất cả 459 trạng thái đã được kiểm tra.
4. Sau khi hoàn tất đo mới, đối chiếu với lần `20261214_154639_303` theo khóa thuật toán, độ dài và trial. Cả 1.102 khóa trùng nhau. Không có chênh lệch ở seed, chuỗi xáo, cờ giải, cờ hợp lệ, timeout, độ dài lời giải hoặc số nút mở rộng. Các tệp mô hình và thuật toán có cùng mã băm giữa hai lần. So sánh này kiểm tra tính lặp lại, không chứng minh hai chương trình độc lập hoàn toàn.
5. Thời gian thực tế thay đổi. Ở độ dài 6, trung vị BFS lần cũ và mới lần lượt là 34,062 và 28,926 giây, IDDFS là 19,896 và 15,369 giây, hai chiều là 33,764 và 34,068 mili giây. Không gộp thời gian của hai lần.

## Dữ liệu cho T21 và cách kiểm tra lại

Dùng `results.csv` và `coverage.csv` ngay cạnh báo cáo này. Tệp `results.csv` ở thư mục gốc dự án là 200 dòng T09 đã được bảo toàn. Các tệp `main_*.jsonl` chứa chuỗi lời giải thực tế và trường `moves` bằng null nếu hết giờ.

Từ thư mục gốc bản đo, chạy các lệnh sau để kiểm tra mà không đo lại.

```powershell
python -B experiments/benchmark_search_algorithms.py --verify search_benchmarks/20261214_172217_956725
python -B experiments/verify_shortest_solutions.py search_benchmarks/20261214_172217_956725
```

Mã SHA-256 của CSV tổng hợp là `b63079a937001d77edfb8a5e073e21ed322741cadd5790f09563664c167ff04e`.
