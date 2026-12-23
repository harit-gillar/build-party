import AppKit
import PDFKit

// usage: pdf2png <in.pdf> <outPrefix> <scale> [pages e.g. 1,2,5 or 3-9]
let a = CommandLine.arguments
guard let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
let outPrefix = a[2]
let scale = CGFloat(Double(a[3]) ?? 1.0)
var pages: [Int] = []
if a.count > 4 {
    for part in a[4].split(separator: ",") {
        if part.contains("-") {
            let b = part.split(separator: "-").map { Int($0)! }
            pages += Array(b[0]...b[1])
        } else { pages.append(Int(part)!) }
    }
} else { pages = Array(1...doc.pageCount) }
print("pageCount \(doc.pageCount)")
for p in pages {
    guard let page = doc.page(at: p - 1) else { continue }
    var b = page.bounds(for: .mediaBox)
    if page.rotation % 180 != 0 { b = CGRect(x: 0, y: 0, width: b.height, height: b.width) }
    let w = Int(b.width * scale), h = Int(b.height * scale)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8,
                               samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                               colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    let ctx = NSGraphicsContext(bitmapImageRep: rep)!
    let cg = ctx.cgContext
    cg.setFillColor(NSColor.white.cgColor)
    cg.fill(CGRect(x: 0, y: 0, width: w, height: h))
    cg.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: cg)
    let data = rep.representation(using: .png, properties: [:])!
    try! data.write(to: URL(fileURLWithPath: "\(outPrefix)-\(p).png"))
    print("page \(p): \(Int(b.width))x\(Int(b.height)) pt -> \(w)x\(h) px")
}
