// Membuat opsi klik kanan saat ekstensi diinstall
chrome.runtime.onInstalled.addListener(() => {
    chrome.contextMenus.create({
      id: "checkBullying",
      title: "🛡️ Cek Deteksi Bullying",
      contexts: ["selection"]
    });
});

// Saat menu diklik
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
    if (info.menuItemId === "checkBullying") {
        const selectedText = info.selectionText;

        // Cek apakah teks kosong
        if (!selectedText || !selectedText.trim()) return;

        try {
            // 1. Kirim ke Flask
            const response = await fetch("http://127.0.0.1:5000/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text: selectedText })
            });

            // Cek jika server Flask error (misal 500 atau 404)
            if (!response.ok) {
                throw new Error(`Server Error: ${response.status}`);
            }

            const data = await response.json();

            // 2. Tampilkan Hasil di Tab Pengguna (TikTok/Sosmed lain)
            // Menggunakan function injection agar aman dari CSP
            if (data.is_bullying) {
                chrome.scripting.executeScript({
                    target: { tabId: tab.id },
                    func: (text, conf) => {
                        alert(`⚠️ PERINGATAN BULLYING!\n\n"${text}"\n\nConfidence: ${conf}%\nAI mendeteksi kalimat ini berpotensi TOXIC.`);
                    },
                    args: [selectedText, data.confidence]
                });
            } else {
                chrome.scripting.executeScript({
                    target: { tabId: tab.id },
                    func: (text, conf) => {
                        alert(`✅ AMAN.\n\n"${text}"\n\nConfidence: ${conf}%\nKalimat ini terlihat positif/netral.`);
                    },
                    args: [selectedText, data.confidence]
                });
            }

        } catch (error) {
            console.error("CyberGuard Error:", error);
            
            // Tampilkan alert error ke user jika koneksi gagal
            chrome.scripting.executeScript({
                target: { tabId: tab.id },
                func: (errMsg) => {
                    alert(`❌ Gagal terhubung ke AI.\n\nDetail: ${errMsg}\n\nPastikan:\n1. 'python app.py' sedang jalan.\n2. Anda sudah install 'flask-cors'.`);
                },
                args: [error.message]
            }).catch(e => console.log("Script injection failed: ", e));
        }
    }
});