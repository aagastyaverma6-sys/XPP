#ifndef XPP_NATIVE_JSON_HPP
#define XPP_NATIVE_JSON_HPP
#include <cctype>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace xppjson {
struct Node {
    enum Kind { Null, Bool, Int, Float, String, Array, Object } kind = Null;
    bool b = false;
    std::int64_t i = 0;
    double f = 0;
    std::string s;
    std::vector<Node> a;
    std::vector<std::pair<std::string, Node>> o;
};
inline void fail() { throw std::runtime_error("Invalid JSON"); }
inline void utf8(std::string& s, unsigned c) {
    if (c <= 0x7f) s += char(c);
    else if (c <= 0x7ff) { s += char(0xc0 | (c >> 6)); s += char(0x80 | (c & 63)); }
    else if (c <= 0xffff) { s += char(0xe0 | (c >> 12)); s += char(0x80 | ((c >> 6) & 63)); s += char(0x80 | (c & 63)); }
    else if (c <= 0x10ffff) { s += char(0xf0 | (c >> 18)); s += char(0x80 | ((c >> 12) & 63)); s += char(0x80 | ((c >> 6) & 63)); s += char(0x80 | (c & 63)); }
    else fail();
}
struct Parser {
    const std::string& s; size_t p = 0;
    void ws() { while (p < s.size() && std::isspace((unsigned char)s[p])) ++p; }
    bool eat(char c) { if (p < s.size() && s[p] == c) { ++p; return true; } return false; }
    unsigned hex4() {
        unsigned n = 0;
        for (int j=0;j<4;j++) {
            if (p >= s.size()) fail();
            char c=s[p++]; n <<= 4;
            if (c >= '0' && c <= '9') n += c-'0';
            else if (c >= 'a' && c <= 'f') n += c-'a'+10;
            else if (c >= 'A' && c <= 'F') n += c-'A'+10;
            else fail();
        }
        return n;
    }
    std::string string() {
        if (!eat('"')) fail();
        std::string out;
        while (p < s.size()) {
            unsigned char c=s[p++];
            if (c == '"') return out;
            if (c < 32) fail();
            if (c != '\\') { out += char(c); continue; }
            if (p >= s.size()) fail();
            char e=s[p++];
            switch(e) {
            case '"': case '\\': case '/': out += e; break;
            case 'b': out += '\b'; break; case 'f': out += '\f'; break;
            case 'n': out += '\n'; break; case 'r': out += '\r'; break;
            case 't': out += '\t'; break;
            case 'u': {
                unsigned u=hex4();
                if (u >= 0xd800 && u <= 0xdbff) {
                    if (!eat('\\') || !eat('u')) fail();
                    unsigned v=hex4(); if (v < 0xdc00 || v > 0xdfff) fail();
                    u=0x10000+((u-0xd800)<<10)+(v-0xdc00);
                } else if (u >= 0xdc00 && u <= 0xdfff) fail();
                utf8(out,u); break;
            }
            default: fail();
            }
        }
        fail(); return {};
    }
    Node value(int depth=0) {
        if (depth > 256) throw std::runtime_error("JSON nesting too deep");
        ws(); if (p >= s.size()) fail();
        Node n;
        if (s[p] == '"') { n.kind=Node::String; n.s=string(); return n; }
        if (eat('[')) {
            n.kind=Node::Array; ws(); if (eat(']')) return n;
            while (true) { n.a.push_back(value(depth+1)); ws(); if (eat(']')) return n; if (!eat(',')) fail(); }
        }
        if (eat('{')) {
            n.kind=Node::Object; ws(); if (eat('}')) return n;
            while (true) {
                ws(); auto key=string(); ws(); if (!eat(':')) fail();
                auto v=value(depth+1); bool replaced=false;
                for (auto& kv:n.o) if (kv.first == key) { kv.second=std::move(v); replaced=true; break; }
                if (!replaced) n.o.push_back({key,std::move(v)});
                ws(); if (eat('}')) return n; if (!eat(',')) fail();
            }
        }
        if (s.compare(p,4,"null")==0) { p+=4; return n; }
        if (s.compare(p,4,"true")==0) { p+=4; n.kind=Node::Bool; n.b=true; return n; }
        if (s.compare(p,5,"false")==0) { p+=5; n.kind=Node::Bool; return n; }
        size_t start=p; eat('-');
        if (!eat('0')) {
            if (p >= s.size() || !std::isdigit((unsigned char)s[p])) fail();
            while (p < s.size() && std::isdigit((unsigned char)s[p])) ++p;
        }
        bool real=false;
        if (eat('.')) {
            real=true; size_t q=p;
            while (p < s.size() && std::isdigit((unsigned char)s[p])) ++p;
            if (q==p) fail();
        }
        if (eat('e') || eat('E')) {
            real=true; if (!eat('+')) eat('-'); size_t q=p;
            while (p < s.size() && std::isdigit((unsigned char)s[p])) ++p;
            if (q==p) fail();
        }
        auto token=s.substr(start,p-start);
        try {
            if (real) { n.kind=Node::Float; n.f=std::stod(token); if (!std::isfinite(n.f)) fail(); }
            else { n.kind=Node::Int; n.i=std::stoll(token); }
        } catch (...) { fail(); }
        return n;
    }
};
inline Node parse(const std::string& s) {
    Parser p{s}; Node n=p.value(); p.ws(); if (p.p != s.size()) fail(); return n;
}
inline std::string quote(const std::string& s) {
    std::ostringstream out; out << '"';
    for (unsigned char c:s) {
        switch(c) {
        case '"': out << "\\\""; break; case '\\': out << "\\\\"; break;
        case '\b': out << "\\b"; break; case '\f': out << "\\f"; break;
        case '\n': out << "\\n"; break; case '\r': out << "\\r"; break;
        case '\t': out << "\\t"; break;
        default:
            if (c < 32) out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << unsigned(c) << std::dec;
            else out << char(c);
        }
    }
    out << '"'; return out.str();
}
inline std::string dump(const Node& n, int indent=-1, bool compact=false, int depth=0) {
    switch(n.kind) {
    case Node::Null: return "null";
    case Node::Bool: return n.b ? "true" : "false";
    case Node::Int: return std::to_string(n.i);
    case Node::Float: {
        if (!std::isfinite(n.f)) throw std::runtime_error("Non-finite JSON number");
        std::ostringstream o; o << std::setprecision(17) << n.f;
        auto s=o.str(); if (s.find_first_of(".eE")==std::string::npos) s += ".0"; return s;
    }
    case Node::String: return quote(n.s);
    default: break;
    }
    bool obj=n.kind==Node::Object;
    size_t count=obj ? n.o.size() : n.a.size();
    std::string out=obj ? "{" : "[";
    for (size_t i=0;i<count;i++) {
        if (i) out += ",";
        if (indent >= 0) out += "\n" + std::string(size_t(indent)*(depth+1),' ');
        else if (i && !compact) out += " ";
        if (obj) out += quote(n.o[i].first) + (compact ? ":" : ": ");
        out += dump(obj ? n.o[i].second : n.a[i],indent,compact,depth+1);
    }
    if (count && indent >= 0) out += "\n" + std::string(size_t(indent)*depth,' ');
    return out + (obj ? "}" : "]");
}
template<class V> Node from_value(const V& v, int depth=0) {
    if (depth > 256) throw std::runtime_error("JSON nesting too deep");
    Node n;
    if (v.is_nil()) return n;
    if (v.is_bool()) { n.kind=Node::Bool; n.b=v.is_true(); }
    else if (v.is_int()) { n.kind=Node::Int; n.i=v.as_int(); }
    else if (v.is_num()) { n.kind=Node::Float; n.f=v.as_double(); }
    else if (v.is_str()) { n.kind=Node::String; n.s=v.as_obj()->s; }
    else if (v.is_list()) { n.kind=Node::Array; for (auto& x:v.as_obj()->items) n.a.push_back(from_value(x,depth+1)); }
    else if (v.is_dict()) { n.kind=Node::Object; for (auto& x:v.as_obj()->pairs) n.o.push_back({x.first,from_value(x.second,depth+1)}); }
    else throw std::runtime_error("Value cannot be serialized to JSON");
    return n;
}
template<class Factory> typename Factory::Value to_value(const Node& n, Factory& f) {
    using V = typename Factory::Value;
    switch (n.kind) {
    case Node::Null: return f.null_value();
    case Node::Bool: return f.bool_value(n.b);
    case Node::Int: return f.int_value(n.i);
    case Node::Float: return f.float_value(n.f);
    case Node::String: return f.string_value(n.s);
    case Node::Array: {
        std::vector<V> a; for (const auto& x:n.a) a.push_back(to_value(x,f));
        return f.list_value(a);
    }
    case Node::Object: {
        std::vector<std::pair<std::string,V>> o;
        for (const auto& x:n.o) o.push_back({x.first,to_value(x.second,f)});
        return f.dict_value(o);
    }
    }
    fail(); return f.null_value();
}
}

namespace xppcsv {
using xppjson::Node;
inline char delimiter(const std::string& s) {
    if (s.size()!=1 || s[0]=='"' || s[0]=='\r' || s[0]=='\n')
        throw std::runtime_error("CSV delimiter must be one non-quote character");
    return s[0];
}
inline Node text(const std::string& s) { Node n; n.kind=Node::String; n.s=s; return n; }
inline std::string cell(const Node& n) {
    if (n.kind==Node::Null) return "";
    if (n.kind==Node::String) return n.s;
    if (n.kind==Node::Bool) return n.b ? "True" : "False";
    return xppjson::dump(n);
}
inline Node read(std::string s, char d) {
    if (s.find_first_of("\r\n")==std::string::npos) {
        std::ifstream f(s, std::ios::binary);
        if (f) { std::ostringstream buf; buf << f.rdbuf(); s=buf.str(); }
    }
    Node result; result.kind=Node::Array;
    Node row; row.kind=Node::Array;
    std::string field; bool quoted=false, started=false;
    auto finish_field=[&] { row.a.push_back(text(field)); field.clear(); started=false; };
    auto finish_row=[&] {
        if (started || !field.empty() || !row.a.empty()) finish_field();
        result.a.push_back(std::move(row)); row=Node{}; row.kind=Node::Array;
    };
    for (size_t i=0;i<s.size();i++) {
        char c=s[i];
        if (quoted) {
            if (c=='"') {
                if (i+1<s.size() && s[i+1]=='"') { field+='"'; ++i; }
                else quoted=false;
            } else field+=c;
        } else if (c=='"' && !started && field.empty()) { quoted=true; started=true; }
        else if (c==d) { finish_field(); }
        else if (c=='\n' || c=='\r') {
            if (c=='\r' && i+1<s.size() && s[i+1]=='\n') ++i;
            finish_row();
        } else { field+=c; started=true; }
    }
    if (started || !field.empty() || !row.a.empty()) finish_row();
    return result;
}
inline std::string write(const Node& rows, char d) {
    if (rows.kind!=Node::Array) throw std::runtime_error("CSV writer needs rows");
    std::string out;
    for (const auto& row:rows.a) {
        if (row.kind!=Node::Array) throw std::runtime_error("CSV row must be a list");
        for (size_t i=0;i<row.a.size();i++) {
            if (i) out+=d;
            auto s=cell(row.a[i]);
            bool quote=s.find(d)!=std::string::npos || s.find_first_of("\"\r\n")!=std::string::npos ||
                       (row.a.size()==1 && s.empty());
            if (quote) out+='"';
            for (char c:s) { if (c=='"') out+='"'; out+=c; }
            if (quote) out+='"';
        }
        out+="\r\n";
    }
    return out;
}
inline Node read_dicts(const Node& rows) {
    Node result; result.kind=Node::Array;
    if (rows.a.empty()) return result;
    const auto& headers=rows.a[0].a;
    for (size_t i=1;i<rows.a.size();i++) {
        Node row; row.kind=Node::Object;
        for (size_t j=0;j<headers.size();j++)
            row.o.push_back({cell(headers[j]),j<rows.a[i].a.size() ? rows.a[i].a[j] : text("")});
        result.a.push_back(std::move(row));
    }
    return result;
}
inline Node write_dicts(const Node& dicts) {
    Node rows; rows.kind=Node::Array;
    if (dicts.kind!=Node::Array) throw std::runtime_error("CSV write_dicts needs a list");
    if (dicts.a.empty()) return rows;
    if (dicts.a[0].kind!=Node::Object) throw std::runtime_error("CSV write_dicts needs dictionaries");
    Node header; header.kind=Node::Array;
    for (auto& kv:dicts.a[0].o) header.a.push_back(text(kv.first));
    rows.a.push_back(header);
    for (const auto& item:dicts.a) {
        Node row; row.kind=Node::Array;
        for (const auto& key:header.a) {
            Node v=text("");
            for (const auto& kv:item.o) if (kv.first==key.s) { v=kv.second; break; }
            row.a.push_back(std::move(v));
        }
        rows.a.push_back(std::move(row));
    }
    return rows;
}
inline std::string markdown(const Node& rows) {
    if (rows.kind!=Node::Array || rows.a.empty()) return "";
    std::string out;
    auto line=[&](const Node& row) {
        std::string s="| ";
        for (size_t i=0;i<row.a.size();i++) { if (i) s+=" | "; s+=cell(row.a[i]); }
        return s+" |";
    };
    out=line(rows.a[0])+"\n| ";
    for (size_t i=0;i<rows.a[0].a.size();i++) { if (i) out+=" | "; out+="---"; }
    out+=" |";
    for (size_t i=1;i<rows.a.size();i++) out+="\n"+line(rows.a[i]);
    return out;
}
inline void write_file(const std::string& path, const Node& rows, char d, bool append) {
    std::ofstream f(path,std::ios::binary | (append ? std::ios::app : std::ios::out));
    if (!f) throw std::runtime_error("Cannot open CSV file");
    f << write(rows,d);
    if (!f) throw std::runtime_error("Cannot write CSV file");
}
inline Node dispatch(unsigned id, const std::vector<Node>& a) {
    if (a.empty()) throw std::runtime_error("CSV operation needs an argument");
    size_t di = (id >= 54 ? 2 : 1);
    char d = di<a.size() && a[di].kind==Node::String ? delimiter(a[di].s) : ',';
    if (id==49 || id==51) {
        if (a[0].kind!=Node::String) throw std::runtime_error("CSV reader needs a string");
        Node rows=read(a[0].s,d); return id==51 ? read_dicts(rows) : rows;
    }
    if (id==50 || id==52 || id==53) {
        Node rows=id==52 ? write_dicts(a[0]) : a[0];
        return text(id==53 ? markdown(rows) : write(rows,d));
    }
    if (a.size()<2 || a[0].kind!=Node::String) throw std::runtime_error("CSV file operation needs a path and rows");
    Node rows=a[1];
    if (id==55) { Node row=rows; rows=Node{}; rows.kind=Node::Array; rows.a.push_back(std::move(row)); }
    if (id==56) {
        rows=write_dicts(rows);
        std::ifstream f(a[0].s,std::ios::binary);
        if (f && f.peek()!=std::ifstream::traits_type::eof() && !rows.a.empty()) rows.a.erase(rows.a.begin());
    }
    write_file(a[0].s,rows,d,id!=54);
    return {};
}
}
#endif
