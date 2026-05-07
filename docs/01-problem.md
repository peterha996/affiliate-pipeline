# Vấn đề & Mục tiêu
**Ngày:** 2026-05-07
**Trạng thái:** Confirmed

## Problem Statement

Người dùng muốn có một hệ thống giúp: nhận link Shopee Affiliate → tự động lấy thông tin sản phẩm → viết bài review giọng văn cá nhân, gần gũi → tạo ảnh (cả lifestyle lẫn banner) có sản phẩm trong bối cảnh → chèn link affiliate → gửi về Telegram cho người dùng duyệt → sau đó đăng lên Facebook Page & Threads theo lịch hẹn trước.

## Mục tiêu

- Kiếm thu nhập thụ động từ tiếp thị liên kết (Shopee Affiliate)
- Bắt đầu nhỏ: 1 Facebook Page + 1 Threads cá nhân
- Tiết kiệm chi phí, chạy trên máy Windows cá nhân
- Tương tác qua bot Telegram

## Quy trình tổng quan

```
Người dùng gửi link SP → Crawl thông tin SP → AI viết bài + tạo ảnh → Gửi Telegram duyệt → Đăng lịch → Đăng FB + Threads
```

## Ngữ cảnh

- Người dùng chưa từng viết bài review trước đây
- Người dùng chưa tạo Facebook Page, sẽ tạo sau
- Threads cá nhân đã có
- Shopee Affiliate đã đăng ký
- Môi trường: Windows, Python, chạy manual (không 24/7)
