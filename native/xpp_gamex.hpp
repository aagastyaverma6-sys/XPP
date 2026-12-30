#ifndef XPP_GAMEX_NATIVE_HPP
#define XPP_GAMEX_NATIVE_HPP

#include <chrono>
#include <cmath>
#include <stdexcept>
#include <string>
#include <thread>
#include <iostream>
#include <random>
#include <vector>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

namespace xppgx {
struct Arg { double number = 0; std::string text; };
struct Result { double number = 0; bool boolean = false; bool is_bool = false; };
inline Result boolean(bool b) { return {0, b, true}; }
#ifdef _WIN32
struct Window {
    HWND hwnd = nullptr;
    HDC dc = nullptr;
    HBITMAP bitmap = nullptr;
    HGDIOBJ old_bitmap = nullptr;
    int width = 0, height = 0, fps = 60;
    bool open = false;
    std::chrono::steady_clock::time_point last;
};
inline Window& window() { static Window w; return w; }
inline void close() {
    auto& w = window();
    w.open = false;
    if (w.dc) {
        if (w.old_bitmap) SelectObject(w.dc, w.old_bitmap);
        if (w.bitmap) DeleteObject(w.bitmap);
        DeleteDC(w.dc);
        w.dc = nullptr; w.bitmap = nullptr; w.old_bitmap = nullptr;
    }
    if (w.hwnd) { DestroyWindow(w.hwnd); w.hwnd = nullptr; }
}
inline LRESULT CALLBACK proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_CLOSE) { window().open = false; return 0; }
    if (msg == WM_ERASEBKGND) return 1;
    if (msg == WM_PAINT) {
        PAINTSTRUCT ps; HDC dc = BeginPaint(hwnd, &ps);
        auto& w = window();
        if (w.dc) BitBlt(dc, 0, 0, w.width, w.height, w.dc, 0, 0, SRCCOPY);
        EndPaint(hwnd, &ps); return 0;
    }
    return DefWindowProcA(hwnd, msg, wp, lp);
}
inline COLORREF color(const std::string& s) {
    if (s.size() == 7 && s[0] == '#') {
        try { auto n = std::stoul(s.substr(1), nullptr, 16);
            return RGB((n >> 16) & 255, (n >> 8) & 255, n & 255);
        } catch (...) {}
    }
    if (s == "white") return RGB(255,255,255);
    if (s == "black") return RGB(0,0,0);
    if (s == "red") return RGB(239,68,68);
    if (s == "green") return RGB(34,197,94);
    if (s == "yellow") return RGB(250,204,21);
    return RGB(59,130,246);
}
inline void init(const std::string& title, int width, int height, int fps) {
    close();
    if (width < 1 || height < 1 || width > 8192 || height > 8192)
        throw std::runtime_error("GameX.init: invalid window dimensions");
    HINSTANCE inst = GetModuleHandleA(nullptr);
    WNDCLASSA wc{}; wc.lpfnWndProc = proc; wc.hInstance = inst;
    wc.lpszClassName = "XPPGameXWindow"; wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    RegisterClassA(&wc);
    RECT r{0,0,width,height}; AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, FALSE);
    auto& w = window(); w.width = width; w.height = height; w.fps = fps > 0 ? fps : 60;
    w.hwnd = CreateWindowA(wc.lpszClassName, title.c_str(),
        WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX,
        CW_USEDEFAULT, CW_USEDEFAULT, r.right-r.left, r.bottom-r.top,
        nullptr, nullptr, inst, nullptr);
    if (!w.hwnd) throw std::runtime_error("GameX.init: could not create window");
    HDC screen = GetDC(w.hwnd);
    w.dc = CreateCompatibleDC(screen);
    w.bitmap = CreateCompatibleBitmap(screen, width, height);
    ReleaseDC(w.hwnd, screen);
    if (!w.dc || !w.bitmap) { close(); throw std::runtime_error("GameX.init: could not create drawing buffer"); }
    w.old_bitmap = SelectObject(w.dc, w.bitmap);
    w.open = true; w.last = std::chrono::steady_clock::now();
    ShowWindow(w.hwnd, SW_SHOW); UpdateWindow(w.hwnd);
}
inline bool poll() {
    MSG msg;
    while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
        if (msg.message == WM_QUIT) window().open = false;
        TranslateMessage(&msg); DispatchMessageA(&msg);
    }
    return window().open;
}
inline double tick() {
    auto& w = window();
    auto target = w.last + std::chrono::microseconds(1000000 / w.fps);
    std::this_thread::sleep_until(target);
    auto now = std::chrono::steady_clock::now();
    double dt = std::chrono::duration<double>(now - w.last).count();
    w.last = now; return dt;
}
inline bool key(std::string name) {
    for (auto& c : name) if (c >= 'A' && c <= 'Z') c += 'a' - 'A';
    int vk = 0;
    if (name == "space" || name == " ") vk = VK_SPACE;
    else if (name == "escape" || name == "esc") vk = VK_ESCAPE;
    else if (name == "left") vk = VK_LEFT;
    else if (name == "right") vk = VK_RIGHT;
    else if (name == "up") vk = VK_UP;
    else if (name == "down") vk = VK_DOWN;
    else if (name == "enter") vk = VK_RETURN;
    else if (name.size() == 1) vk = (unsigned char)name[0] - ('a' <= name[0] && name[0] <= 'z' ? 32 : 0);
    return vk && (GetAsyncKeyState(vk) & 0x8000);
}
inline void rect(int x, int y, int width, int height, COLORREF col) {
    auto& w = window(); if (!w.dc || width <= 0 || height <= 0) return;
    RECT r{x,y,x+width,y+height}; HBRUSH b = CreateSolidBrush(col);
    FillRect(w.dc, &r, b); DeleteObject(b);
}
#endif

// Native builtin IDs are shared by the VM and the C++ code generator.
inline Result call(unsigned id, const std::vector<Arg>& a) {
    auto n = [&](size_t i, double d = 0) { return i < a.size() ? a[i].number : d; };
    auto s = [&](size_t i, const char* d = "") { return i < a.size() ? a[i].text : std::string(d); };
    if (id == 37 || id == 38) {
        double seconds = n(0) / (id == 38 ? 1000.0 : 1.0);
        if (seconds > 0) std::this_thread::sleep_for(std::chrono::duration<double>(seconds));
        return {};
    }
    if (id == 39 || id == 40) {
#ifdef _WIN32
        HANDLE h = GetStdHandle(STD_OUTPUT_HANDLE);
        DWORD mode;
        if (GetConsoleMode(h, &mode)) SetConsoleMode(h, mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING);
#endif
        if (id == 39) std::cout << "\033[2J\033[H";
        else std::cout << "\033[" << (int)n(0,1) << ";" << (int)n(1,1) << "H";
        std::cout.flush(); return {};
    }
    if (id == 43) {
        const auto op = s(0); const double x = n(1), y = n(2);
        double v = 0;
        if (op == "sin") v = std::sin(x);
        else if (op == "cos") v = std::cos(x);
        else if (op == "tan") v = std::tan(x);
        else if (op == "asin") v = std::asin(x);
        else if (op == "acos") v = std::acos(x);
        else if (op == "atan") v = std::atan(x);
        else if (op == "atan2") v = std::atan2(x,y);
        else if (op == "sinh") v = std::sinh(x);
        else if (op == "cosh") v = std::cosh(x);
        else if (op == "tanh") v = std::tanh(x);
        else if (op == "asinh") v = std::asinh(x);
        else if (op == "acosh") v = std::acosh(x);
        else if (op == "atanh") v = std::atanh(x);
        else if (op == "exp") v = std::exp(x);
        else if (op == "exp2") v = std::exp2(x);
        else if (op == "expm1") v = std::expm1(x);
        else if (op == "log") v = std::log(x);
        else if (op == "log2") v = std::log2(x);
        else if (op == "log10") v = std::log10(x);
        else if (op == "log1p") v = std::log1p(x);
        else if (op == "floor") v = std::floor(x);
        else if (op == "ceil") v = std::ceil(x);
        else if (op == "trunc") v = std::trunc(x);
        else if (op == "hypot") v = std::hypot(x,y);
        else if (op == "erf") v = std::erf(x);
        else if (op == "erfc") v = std::erfc(x);
        else if (op == "gamma") v = std::tgamma(x);
        else if (op == "lgamma") v = std::lgamma(x);
        else throw std::runtime_error("Unknown native math operation: " + op);
        if (!std::isfinite(v)) throw std::runtime_error("Math domain or range error in " + op);
        return {v};
    }
    if (id == 41) {
        static std::mt19937 rng(std::random_device{}());
        static std::uniform_real_distribution<double> dist(0.0, 1.0);
        return {dist(rng)};
    }
#ifdef _WIN32
    auto& w = window();
    switch (id) {
    case 26: init(s(0, "GameX"), (int)n(1,800), (int)n(2,600), (int)n(3,60)); return boolean(true);
    case 27: return boolean(poll());
    case 28: return {tick()};
    case 29:
        if (w.hwnd && w.dc) { HDC dc = GetDC(w.hwnd);
            BitBlt(dc,0,0,w.width,w.height,w.dc,0,0,SRCCOPY); ReleaseDC(w.hwnd,dc); }
        return {};
    case 30: rect(0,0,w.width,w.height,color(s(0,"#0b1120"))); return {};
    case 31: rect((int)n(0),(int)n(1),(int)n(2),(int)n(3),color(s(4))); return {};
    case 32: {
        if (!w.dc) return {};
        int x=(int)n(0), y=(int)n(1), r=(int)n(2);
        HBRUSH b=CreateSolidBrush(color(s(3))); HGDIOBJ old=SelectObject(w.dc,b);
        HGDIOBJ pen=SelectObject(w.dc,GetStockObject(NULL_PEN));
        Ellipse(w.dc,x-r,y-r,x+r,y+r); SelectObject(w.dc,pen); SelectObject(w.dc,old); DeleteObject(b); return {};
    }
    case 33: {
        if (!w.dc) return {};
        int size=(int)n(4,14);
        HFONT f=CreateFontA(-size,0,0,0,FW_NORMAL,FALSE,FALSE,FALSE,DEFAULT_CHARSET,
            OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,ANTIALIASED_QUALITY,DEFAULT_PITCH,"Segoe UI");
        HGDIOBJ old=SelectObject(w.dc,f); SetBkMode(w.dc,TRANSPARENT); SetTextColor(w.dc,color(s(3,"white")));
        auto t=s(0); TextOutA(w.dc,(int)n(1),(int)n(2),t.c_str(),(int)t.size());
        SelectObject(w.dc,old); DeleteObject(f); return {};
    }
    case 34: {
        if (!w.dc) return {};
        HPEN p=CreatePen(PS_SOLID,(int)n(5,2),color(s(4,"white"))); HGDIOBJ old=SelectObject(w.dc,p);
        MoveToEx(w.dc,(int)n(0),(int)n(1),nullptr); LineTo(w.dc,(int)n(2),(int)n(3));
        SelectObject(w.dc,old); DeleteObject(p); return {};
    }
    case 35: return boolean(key(s(0)));
    case 36: close(); return {};
    }
#else
    if (id == 26) throw std::runtime_error("Native GameX window backend is available on Windows");
    if (id == 27 || id == 35) return boolean(false);
#endif
    throw std::runtime_error("Unknown native GameX builtin");
}
}
#endif
