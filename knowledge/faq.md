# Trợ lý Git cho sinh viên

Phạm vi gồm các thao tác Git cơ bản trong repo bài lab. Nội dung được diễn giải bằng tiếng
Việt từ tài liệu Git chính thức. Tên lệnh nằm trong câu trả lời để người nghe tra lại.

Nguồn tham khảo

- [Git Reference](https://git-scm.com/docs)
- [Pro Git · Git Basics](https://git-scm.com/book/en/v2/Git-Basics-Summary)

## Khởi tạo kho Git mới trong thư mục có sẵn dùng lệnh gì?
Dùng git init trong thư mục dự án. Lệnh tạo cấu trúc kho Git tại thư mục đó. Sau đó dùng git add để chọn nội dung và git commit để tạo commit đầu tiên.

## Clone repo từ URL về máy như thế nào?
Dùng git clone, theo sau là URL của kho. Git tải lịch sử theo cấu hình sao chép và tạo thư mục dự án có bản làm việc. Sau khi lệnh xong, chuyển vào thư mục vừa được tạo.

## Kiểm tra trạng thái tệp đã sửa và tệp chưa theo dõi ở đâu?
Dùng git status. Kết quả cho biết nhánh hiện hành, các thay đổi đã đưa vào vùng chờ, các thay đổi chưa đưa vào vùng chờ và tệp chưa được theo dõi.

## Stage một tệp riêng lẻ trước khi commit bằng cách nào?
Dùng git add, theo sau là đường dẫn của đúng tệp. Git đưa nội dung hiện tại của tệp vào vùng chờ. Nếu sửa tiếp sau đó, chạy lại git add để đưa bản mới vào vùng chờ.

## Xem từng dòng đã thay đổi trước khi stage bằng lệnh nào?
Dùng git diff để xem phần chênh lệch giữa bản làm việc và vùng chờ của các tệp Git theo dõi. Git hiển thị các dòng thêm và xóa, giúp kiểm tra nội dung trước khi đưa vào vùng chờ.

## Tạo một commit có thông điệp mô tả như thế nào?
Dùng git commit với tùy chọn gạch m và thông điệp trong dấu ngoặc kép. Commit lưu một ảnh chụp từ vùng chờ. Viết thông điệp ngắn, nêu thay đổi chính.

## Xem lịch sử commit với mã rút gọn dạng một dòng thế nào?
Dùng git log với tùy chọn hai gạch oneline. Mỗi dòng hiển thị mã commit rút gọn và dòng đầu của thông điệp commit.

## Tạo nhánh mới và chuyển sang nhánh đó trong một lệnh?
Dùng git switch với tùy chọn gạch c, theo sau là tên nhánh mới. Ví dụ, git switch gạch c feature-docs tạo nhánh feature-docs từ vị trí hiện tại và chuyển sang nhánh đó.

## Liệt kê các nhánh cục bộ và nhận biết nhánh hiện tại?
Chạy git branch. Nhánh hiện hành có dấu sao phía trước trong kết quả. Thêm tùy chọn gạch a để xem cả các nhánh theo dõi từ xa.

## Cất tạm thay đổi đang làm dở để chuyển việc bằng stash thế nào?
Dùng git stash push để cất thay đổi theo dõi được. Thêm tùy chọn gạch u nếu cần cất cả tệp chưa được theo dõi. Khi quay lại, git stash apply áp dụng bản đã cất và giữ bản đó trong danh sách stash.

## Tải cập nhật từ remote mà chưa tích hợp vào nhánh đang làm?
Dùng git fetch, theo sau là tên remote, thường là origin. Lệnh tải dữ liệu và cập nhật các tham chiếu theo dõi từ xa tương ứng. Bạn có thể xem thay đổi rồi mới quyết định tích hợp vào nhánh hiện tại.

## Pull chỉ khi có thể fast-forward bằng cách nào?
Dùng git pull với tùy chọn hai gạch ff-only. Git tải dữ liệu và chỉ cập nhật nhánh hiện tại khi có thể tiến thẳng theo lịch sử. Nếu hai nhánh đã phân kỳ, lệnh dừng và báo lỗi.

## Push nhánh mới lần đầu và đặt upstream để lần sau dùng git push?
Dùng git push với tùy chọn gạch u, tên remote và tên nhánh. Ví dụ, git push gạch u origin feature-docs. Khi đẩy thành công, Git thiết lập nhánh upstream để theo dõi.

## Bỏ stage hoặc unstage tệp mà vẫn giữ các sửa đổi?
Dùng git restore với tùy chọn hai gạch staged, theo sau là đường dẫn tệp. Lệnh cập nhật vùng chờ từ commit hiện tại và giữ nội dung của tệp ở bản làm việc.

## Đổi tên tệp trong repo bằng git mv như thế nào?
Dùng git mv, theo sau là đường dẫn cũ và đường dẫn mới. Lệnh đổi tên hoặc chuyển tệp sang đường dẫn khác và cập nhật vùng chờ. Sau đó tạo commit để lưu thay đổi.

## Thêm quy tắc gitignore cho tệp sinh tự động như thế nào?
Thêm mẫu đường dẫn phù hợp vào tệp chấm gitignore. Ví dụ, dòng build gạch chéo khớp thư mục build theo vị trí và quy tắc của tệp chấm gitignore. Quy tắc bỏ qua áp dụng cho tệp chưa được theo dõi, còn tệp Git đang theo dõi vẫn được giữ trong Git.

## Gắn nhãn phiên bản bằng tag nhẹ như thế nào?
Dùng git tag, theo sau là tên tag, ví dụ v1.0. Lệnh tạo tag nhẹ trỏ tới commit hiện tại nếu không chỉ định commit khác. Chạy git tag để xem danh sách tag.

## Xem chi tiết các dòng đã sửa trong một commit theo mã bằng lệnh nào?
Dùng git show, theo sau là mã commit. Với commit thường, kết quả hiển thị thông điệp và phần chênh lệch của commit. Có thể dùng mã rút gọn khi mã đó xác định duy nhất một commit.

## Xem URL của origin và địa chỉ fetch, push của remote bằng lệnh nào?
Dùng git remote với tùy chọn gạch v. Kết quả liệt kê tên remote và URL dùng để tải hoặc đẩy dữ liệu. Hai URL có thể giống hoặc khác nhau tùy cấu hình.

## Kiểm tra danh tính tác giả Git trong riêng repo hiện tại?
Dùng git config với tùy chọn hai gạch local và tên mục user.name hoặc user.email để đọc giá trị cấu hình trong repo. Nếu chưa có giá trị cục bộ, dùng git config hai gạch show-origin kèm tên mục để kiểm tra giá trị Git đọc được và nguồn của nó.
