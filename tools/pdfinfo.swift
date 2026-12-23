import Foundation
import PDFKit
let d = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
print("pages \(d.pageCount)")
for i in 0..<d.pageCount { let b = d.page(at: i)!.bounds(for: .mediaBox); print(String(format: "  p%d  %.2f x %.2f pt  (%.1f x %.1f mm)", i + 1, b.width, b.height, b.width / 72 * 25.4, b.height / 72 * 25.4)) }
