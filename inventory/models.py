from django.db import models
from django.conf import settings  # THÊM DÒNG NÀY
from django.core.validators import MinValueValidator
from products.models import SanPham
from partners.models import NhaCungCap, KhachHang


class NhapKho(models.Model):
    ma_phieu = models.CharField(max_length=50, unique=True)
    ngay_nhap = models.DateTimeField(auto_now_add=True)
    nha_cung_cap = models.ForeignKey(NhaCungCap, on_delete=models.CASCADE)
    nguoi_lap = models.ForeignKey(settings.AUTH_USER_MODEL,
                                  on_delete=models.CASCADE)  # SỬA THÀNH settings.AUTH_USER_MODEL
    tong_tien = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    ghi_chu = models.TextField(blank=True, null=True)
    ngay_tao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ma_phieu

    def save(self, *args, **kwargs):
        if not self.ma_phieu:
            last_phieu = NhapKho.objects.order_by('-id').first()
            if last_phieu:
                last_number = int(last_phieu.ma_phieu.split('-')[-1])
                self.ma_phieu = f'NK-{last_number + 1:04d}'
            else:
                self.ma_phieu = 'NK-0001'
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Phiếu nhập kho"
        verbose_name_plural = "Phiếu nhập kho"


class ChiTietNhapKho(models.Model):
    phieu_nhap = models.ForeignKey(NhapKho, on_delete=models.CASCADE, related_name='chi_tiet_nhap')
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE)
    so_luong = models.IntegerField(validators=[MinValueValidator(1)])
    don_gia = models.DecimalField(max_digits=15, decimal_places=2)
    thanh_tien = models.DecimalField(max_digits=15, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.thanh_tien = self.so_luong * self.don_gia
        super().save(*args, **kwargs)

        # Cập nhật tồn kho sản phẩm
        self.san_pham.ton_kho += self.so_luong
        self.san_pham.save()

    def __str__(self):
        return f"{self.san_pham.ten_san_pham} - {self.so_luong}"

    class Meta:
        verbose_name = "Chi tiết nhập kho"
        verbose_name_plural = "Chi tiết nhập kho"


class XuatKho(models.Model):
    ma_phieu = models.CharField(max_length=50, unique=True)
    ngay_xuat = models.DateTimeField(auto_now_add=True)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE)
    nguoi_lap = models.ForeignKey(settings.AUTH_USER_MODEL,
                                  on_delete=models.CASCADE)  # SỬA THÀNH settings.AUTH_USER_MODEL
    tong_tien = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    ghi_chu = models.TextField(blank=True, null=True)
    ngay_tao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ma_phieu

    def save(self, *args, **kwargs):
        if not self.ma_phieu:
            last_phieu = XuatKho.objects.order_by('-id').first()
            if last_phieu:
                last_number = int(last_phieu.ma_phieu.split('-')[-1])
                self.ma_phieu = f'XK-{last_number + 1:04d}'
            else:
                self.ma_phieu = 'XK-0001'
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Phiếu xuất kho"
        verbose_name_plural = "Phiếu xuất kho"


class ChiTietXuatKho(models.Model):
    phieu_xuat = models.ForeignKey(XuatKho, on_delete=models.CASCADE, related_name='chi_tiet_xuat')
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE)
    so_luong = models.IntegerField(validators=[MinValueValidator(1)])
    don_gia = models.DecimalField(max_digits=15, decimal_places=2)
    thanh_tien = models.DecimalField(max_digits=15, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.thanh_tien = self.so_luong * self.don_gia
        super().save(*args, **kwargs)

        # Trừ tồn kho sản phẩm
        if self.san_pham.ton_kho >= self.so_luong:
            self.san_pham.ton_kho -= self.so_luong
            self.san_pham.save()

    def __str__(self):
        return f"{self.san_pham.ten_san_pham} - {self.so_luong}"

    class Meta:
        verbose_name = "Chi tiết xuất kho"
        verbose_name_plural = "Chi tiết xuất kho"