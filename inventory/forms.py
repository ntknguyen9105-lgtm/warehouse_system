from django import forms
from .models import NhapKho, XuatKho, ChiTietNhapKho, ChiTietXuatKho
from partners.models import NhaCungCap, KhachHang
from products.models import DanhMucSanPham


class NhapKhoForm(forms.ModelForm):
    ten_nha_cung_cap = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập tên nhà cung cấp...',
            'list': 'nhaCungCapList'
        })
    )

    class Meta:
        model = NhapKho
        fields = ['ghi_chu']
        widgets = {
            'ghi_chu': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Ghi chú...'
            }),
        }


class XuatKhoForm(forms.ModelForm):
    ten_khach_hang = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập tên khách hàng...',
            'list': 'khachHangList'
        })
    )

    class Meta:
        model = XuatKho
        fields = ['ghi_chu']
        widgets = {
            'ghi_chu': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Ghi chú...'
            }),
        }


class ChiTietSanPhamForm(forms.Form):
    ten_san_pham = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control ten-san-pham',
            'placeholder': 'Nhập tên sản phẩm...',
            'list': 'sanPhamList'
        })
    )
    danh_muc = forms.ModelChoiceField(
        queryset=DanhMucSanPham.objects.all(),
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control danh-muc'
        })
    )
    so_luong = forms.IntegerField(
        min_value=1,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control so-luong',
            'placeholder': 'Số lượng',
            'min': 1
        })
    )
    don_gia = forms.DecimalField(
        max_digits=15,
        decimal_places=2,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control don-gia',
            'placeholder': 'Đơn giá',
            'step': '0.01',
            'min': 0
        })
    )