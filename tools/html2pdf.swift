import AppKit
import WebKit
import PDFKit

// usage: html2pdf <in.html> <out.pdf>
// Every element with class "sheet" becomes one PDF page, sized to that element (1 CSS px = 1 pt).

final class Renderer: NSObject, WKNavigationDelegate {
    let web: WKWebView
    let out: URL
    let window: NSWindow

    init(html: URL, out: URL) {
        let cfg = WKWebViewConfiguration()
        let frame = CGRect(x: 0, y: 0, width: 1000, height: 900)
        web = WKWebView(frame: frame, configuration: cfg)
        window = NSWindow(contentRect: frame, styleMask: [.borderless], backing: .buffered, defer: false)
        window.contentView = web
        self.out = out
        super.init()
        web.navigationDelegate = self
        web.loadFileURL(html, allowingReadAccessTo: URL(fileURLWithPath: "/"))
    }

    func webView(_ w: WKWebView, didFinish nav: WKNavigation!) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) { self.capture() }
    }

    func webView(_ w: WKWebView, didFail nav: WKNavigation!, withError error: Error) {
        FileHandle.standardError.write("load failed: \(error)\n".data(using: .utf8)!)
        exit(2)
    }

    func capture() {
        let js = "JSON.stringify(Array.from(document.querySelectorAll('.sheet')).map(e=>{const r=e.getBoundingClientRect();return [r.left+window.scrollX,r.top+window.scrollY,r.width,r.height]}))"
        web.evaluateJavaScript(js) { res, err in
            guard let s = res as? String,
                  let rects = try? JSONSerialization.jsonObject(with: s.data(using: .utf8)!) as? [[Double]] else {
                FileHandle.standardError.write("no sheets: \(String(describing: err))\n".data(using: .utf8)!)
                exit(3)
            }
            let doc = PDFDocument()
            func next(_ i: Int) {
                if i == rects.count {
                    doc.write(to: self.out)
                    print("pages \(rects.count)")
                    exit(0)
                }
                let r = rects[i]
                let c = WKPDFConfiguration()
                c.rect = CGRect(x: r[0], y: r[1], width: r[2], height: r[3])
                self.web.createPDF(configuration: c) { result in
                    switch result {
                    case .success(let data):
                        if let d = PDFDocument(data: data), let p = d.page(at: 0) {
                            doc.insert(p, at: doc.pageCount)
                            if d.pageCount > 1 { print("warning: sheet \(i + 1) produced \(d.pageCount) pages") }
                        }
                    case .failure(let e):
                        FileHandle.standardError.write("pdf failed: \(e)\n".data(using: .utf8)!)
                        exit(4)
                    }
                    next(i + 1)
                }
            }
            next(0)
        }
    }
}

let a = CommandLine.arguments
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let r = Renderer(html: URL(fileURLWithPath: a[1]), out: URL(fileURLWithPath: a[2]))
DispatchQueue.main.asyncAfter(deadline: .now() + 60) { FileHandle.standardError.write("timeout\n".data(using: .utf8)!); exit(5) }
app.run()
