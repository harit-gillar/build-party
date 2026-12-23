import AppKit
import PDFKit

// usage: pdfscan <in.pdf> <out.tsv> [minFontSize]
// Emits one line per text run: page <tab> fontSize <tab> x <tab> y <tab> fontName <tab> text
// (x, y are the run's first character origin in page points, origin bottom left)
let a = CommandLine.arguments
guard let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
let minSize = a.count > 3 ? CGFloat(Double(a[3]) ?? 0) : 0
var out = ""
print("pages \(doc.pageCount)")
if let p0 = doc.page(at: 0) {
    let b = p0.bounds(for: .mediaBox)
    print("page1 mediaBox \(b.width)x\(b.height) rotation \(p0.rotation)")
}
for i in 0..<doc.pageCount {
    autoreleasepool {
        guard let page = doc.page(at: i), let s = page.attributedString else { return }
        let ns = s.string as NSString
        s.enumerateAttribute(.font, in: NSRange(location: 0, length: s.length), options: []) { val, range, _ in
            guard let f = val as? NSFont else { return }
            if f.pointSize < minSize { return }
            let text = ns.substring(with: range).trimmingCharacters(in: .whitespacesAndNewlines)
            if text.isEmpty { return }
            let cb = page.characterBounds(at: range.location)
            let clean = text.replacingOccurrences(of: "\n", with: " ").replacingOccurrences(of: "\t", with: " ")
            out += "\(i + 1)\t\(String(format: "%.1f", f.pointSize))\t\(Int(cb.origin.x))\t\(Int(cb.origin.y))\t\(f.fontName)\t\(clean)\n"
        }
    }
}
try! out.write(toFile: a[2], atomically: true, encoding: .utf8)
print("wrote \(out.split(separator: "\n").count) runs")
