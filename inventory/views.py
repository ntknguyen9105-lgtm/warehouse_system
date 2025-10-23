from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import NhapKho, XuatKho, ChiTietNhapKho, ChiTietXuatKho
from .forms import NhapKhoForm, XuatKhoForm, ChiTietSanPhamForm
from products.models import SanPham, DanhMucSanPham, DonViTinh
from partners.models import NhaCungCap, KhachHang


@login_required
def danh_sach_nhap(request):
    phieu_nhap = NhapKho.objects.all().order_by('-ngay_tao')
    return render(request, 'inventory/nhap_list.html', {'phieu_nhap': phieu_nhap})


@login_required
def danh_sach_xuat(request):
    phieu_xuat = XuatKho.objects.all().order_by('-ngay_tao')
    return render(request, 'inventory/xuat_list.html', {'phieu_xuat': phieu_xuat})


@login_required
@transaction.atomic
def nhap_kho_create(request):
    if request.method == 'POST':
        form = NhapKhoForm(request.POST)
        if form.is_valid():
            # Xử lý nhà cung cấp (tạo mới hoặc lấy từ database)
            ten_nha_cung_cap = form.cleaned_data['ten_nha_cung_cap']

            # Tìm hoặc tạo nhà cung cấp mới
            nha_cung_cap, created = NhaCungCap.objects.get_or_create(
                ten_nha_cung_cap=ten_nha_cung_cap,
                defaults={
                    'ma_nha_cung_cap': f'NCC-{NhaCungCap.objects.count() + 1:04d}',
                    'dia_chi': 'Chưa cập nhật',
                    'dien_thoai': 'Chưa cập nhật'
                }
            )

            # Tạo phiếu nhập
            phieu_nhap = form.save(commit=False)
            phieu_nhap.nguoi_lap = request.user
            phieu_nhap.nha_cung_cap = nha_cung_cap

            # Tạo mã phiếu tự động
            last_phieu = NhapKho.objects.order_by('-id').first()
            if last_phieu:
                last_number = int(last_phieu.ma_phieu.split('-')[-1])
                phieu_nhap.ma_phieu = f'NK-{last_number + 1:04d}'
            else:
                phieu_nhap.ma_phieu = 'NK-0001'

            phieu_nhap.save()

            # Xử lý chi tiết sản phẩm
            ten_san_phams = request.POST.getlist('ten_san_pham')
            danh_muc_ids = request.POST.getlist('danh_muc')
            so_luongs = request.POST.getlist('so_luong')
            don_gias = request.POST.getlist('don_gia')

            total_amount = 0
            for i in range(len(ten_san_phams)):
                if ten_san_phams[i] and danh_muc_ids[i] and so_luongs[i] and don_gias[i]:
                    try:
                        # Tìm hoặc tạo sản phẩm mới
                        danh_muc = DanhMucSanPham.objects.get(id=danh_muc_ids[i])
                        don_vi_tinh, _ = DonViTinh.objects.get_or_create(ten_don_vi='Cái')

                        san_pham, created = SanPham.objects.get_or_create(
                            ten_san_pham=ten_san_phams[i],
                            defaults={
                                'ma_san_pham': f'SP-{SanPham.objects.count() + 1:04d}',
                                'danh_muc': danh_muc,
                                'don_vi_tinh': don_vi_tinh,
                                'gia_nhap': float(don_gias[i]),
                                'gia_ban': float(don_gias[i]) * 1.3,  # Giá bán = giá nhập * 1.3
                                'ton_kho': 0
                            }
                        )

                        # Tạo chi tiết nhập kho
                        chi_tiet = ChiTietNhapKho(
                            phieu_nhap=phieu_nhap,
                            san_pham=san_pham,
                            so_luong=int(so_luongs[i]),
                            don_gia=float(don_gias[i])
                        )
                        chi_tiet.save()
                        total_amount += chi_tiet.thanh_tien

                    except Exception as e:
                        messages.error(request, f'Lỗi khi xử lý sản phẩm {ten_san_phams[i]}: {str(e)}')
                        continue

            # Cập nhật tổng tiền
            phieu_nhap.tong_tien = total_amount
            phieu_nhap.save()

            messages.success(request, f'Tạo phiếu nhập kho {phieu_nhap.ma_phieu} thành công!')
            return redirect('danh_sach_nhap')
    else:
        form = NhapKhoForm()

    danh_muc_list = DanhMucSanPham.objects.all()
    nha_cung_cap_list = NhaCungCap.objects.all()[:10]  # Lấy 10 NCC gần nhất cho gợi ý
    san_pham_list = SanPham.objects.all()[:10]  # Lấy 10 SP gần nhất cho gợi ý

    return render(request, 'inventory/nhap_form.html', {
        'form': form,
        'danh_muc_list': danh_muc_list,
        'nha_cung_cap_list': nha_cung_cap_list,
        'san_pham_list': san_pham_list,
        'title': 'Tạo phiếu nhập kho'
    })


@login_required
@transaction.atomic
def xuat_kho_create(request):
    if request.method == 'POST':
        form = XuatKhoForm(request.POST)
        if form.is_valid():
            # Xử lý khách hàng (tạo mới hoặc lấy từ database)
            ten_khach_hang = form.cleaned_data['ten_khach_hang']

            # Tìm hoặc tạo khách hàng mới
            khach_hang, created = KhachHang.objects.get_or_create(
                ten_khach_hang=ten_khach_hang,
                defaults={
                    'ma_khach_hang': f'KH-{KhachHang.objects.count() + 1:04d}',
                    'dia_chi': 'Chưa cập nhật',
                    'dien_thoai': 'Chưa cập nhật'
                }
            )

            # Tạo phiếu xuất
            phieu_xuat = form.save(commit=False)
            phieu_xuat.nguoi_lap = request.user
            phieu_xuat.khach_hang = khach_hang

            # Tạo mã phiếu tự động
            last_phieu = XuatKho.objects.order_by('-id').first()
            if last_phieu:
                last_number = int(last_phieu.ma_phieu.split('-')[-1])
                phieu_xuat.ma_phieu = f'XK-{last_number + 1:04d}'
            else:
                phieu_xuat.ma_phieu = 'XK-0001'

            phieu_xuat.save()

            # Xử lý chi tiết sản phẩm
            ten_san_phams = request.POST.getlist('ten_san_pham')
            danh_muc_ids = request.POST.getlist('danh_muc')
            so_luongs = request.POST.getlist('so_luong')
            don_gias = request.POST.getlist('don_gia')

            total_amount = 0
            for i in range(len(ten_san_phams)):
                if ten_san_phams[i] and danh_muc_ids[i] and so_luongs[i] and don_gias[i]:
                    try:
                        # Tìm sản phẩm theo tên
                        san_pham = SanPham.objects.filter(ten_san_pham__icontains=ten_san_phams[i]).first()

                        if not san_pham:
                            messages.error(request, f'Sản phẩm "{ten_san_phams[i]}" không tồn tại trong kho!')
                            continue

                        # Kiểm tra tồn kho
                        if san_pham.ton_kho < int(so_luongs[i]):
                            messages.error(request,
                                           f'Sản phẩm "{san_pham.ten_san_pham}" chỉ còn {san_pham.ton_kho} trong kho!')
                            continue

                        # Tạo chi tiết xuất kho
                        chi_tiet = ChiTietXuatKho(
                            phieu_xuat=phieu_xuat,
                            san_pham=san_pham,
                            so_luong=int(so_luongs[i]),
                            don_gia=float(don_gias[i])
                        )
                        chi_tiet.save()
                        total_amount += chi_tiet.thanh_tien

                    except Exception as e:
                        messages.error(request, f'Lỗi khi xử lý sản phẩm {ten_san_phams[i]}: {str(e)}')
                        continue

            # Cập nhật tổng tiền
            phieu_xuat.tong_tien = total_amount
            phieu_xuat.save()

            messages.success(request, f'Tạo phiếu xuất kho {phieu_xuat.ma_phieu} thành công!')
            return redirect('danh_sach_xuat')
    else:
        form = XuatKhoForm()

    danh_muc_list = DanhMucSanPham.objects.all()
    khach_hang_list = KhachHang.objects.all()[:10]  # Lấy 10 KH gần nhất cho gợi ý
    san_pham_list = SanPham.objects.all()[:10]  # Lấy 10 SP gần nhất cho gợi ý

    return render(request, 'inventory/xuat_form.html', {
        'form': form,
        'danh_muc_list': danh_muc_list,
        'khach_hang_list': khach_hang_list,
        'san_pham_list': san_pham_list,
        'title': 'Tạo phiếu xuất kho'
    })


@login_required
def nhap_kho_detail(request, pk):
    phieu_nhap = get_object_or_404(NhapKho, pk=pk)
    chi_tiet = phieu_nhap.chi_tiet_nhap.all()
    return render(request, 'inventory/nhap_detail.html', {
        'phieu_nhap': phieu_nhap,
        'chi_tiet': chi_tiet
    })


@login_required
def xuat_kho_detail(request, pk):
    phieu_xuat = get_object_or_404(XuatKho, pk=pk)
    chi_tiet = phieu_xuat.chi_tiet_xuat.all()
    return render(request, 'inventory/xuat_detail.html', {
        'phieu_xuat': phieu_xuat,
        'chi_tiet': chi_tiet
    })


def tao_phieu_xuat(request):
    san_pham_list = SanPham.objects.all()
    danh_muc_list = DanhMucSanPham.objects.all()
    don_vi_tinh_list = SanPham.objects.values_list('don_vi_tinh', flat=True).distinct()

    context = {
        'san_pham_list': san_pham_list,
        'danh_muc_list': danh_muc_list,
        'don_vi_tinh_list': don_vi_tinh_list,
        # ... các context khác
    }
    return render(request, 'xuat_form.html', context)