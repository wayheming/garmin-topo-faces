import CoreGraphics
for w in CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as! [[String: Any]] {
    let owner = w["kCGWindowOwnerName"] as? String ?? ""
    if owner.lowercased().contains("connectiq") || owner.lowercased().contains("simulator") || owner.contains("Connect IQ") {
        let b = w["kCGWindowBounds"] as! [String: Any]
        print(w["kCGWindowNumber"]!, owner, b["Width"]!, b["Height"]!)
    }
}
