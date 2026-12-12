import asyncio, sys
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        errors = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        
        print("Navigating to http://localhost:8766/vi/...")
        await page.goto("http://localhost:8766/vi/")
        await page.wait_for_selector("#btnAiAlign")
        
        btn_text = await page.locator("#btnAiAlign").text_content()
        btn_title = await page.locator("#btnAiAlign").get_attribute("title")
        print("btnAiAlign text:", repr(btn_text.strip() if btn_text else ""))
        print("btnAiAlign title:", repr(btn_title))
        
        # Test AI config dialog
        await page.locator("#btnAiConfig").click()
        is_open = await page.locator("#aiConfigDlg").evaluate("el => el.open")
        print("aiConfigDlg open after click:", is_open)
        
        val_url = await page.locator("#aiApiUrlInput").input_value()
        val_lang = await page.locator("#aiApiLangSelect").input_value()
        print("Config URL:", val_url)
        print("Config Lang:", val_lang)
        
        # Close config dialog
        await page.locator('#aiConfigDlg button[value="cancel"]').click()
        is_closed = await page.locator("#aiConfigDlg").evaluate("el => !el.open")
        print("aiConfigDlg closed:", is_closed)
        
        # Test applyAiAlignment & Undo/Redo logic
        res = await page.evaluate("""() => {
            const lyricsEl = document.getElementById('lyrics');
            lyricsEl.value = 'Một chiều mưa rơi/ trôi đi bao ký ức\\nĐã qua lâu rồi!';
            lyricsEl.dispatchEvent(new Event('input', { bubbles: true }));
            
            const S = window.J.ui;
            const beforeTimes = JSON.stringify(S.project.timing.lineTimes);
            const beforeOv = JSON.stringify(S.project.overrides);
            
            // Mock alignment data as returned by Modal API
            const mockData = {
                success: true,
                lines: [
                    {
                        index: 0,
                        source_line: 0,
                        raw_text: 'Một chiều mưa rơi/ trôi đi bao ký ức',
                        start: 1.5,
                        end: 4.2,
                        cuts: [{ after_word: 3, time: 2.8 }]
                    },
                    {
                        index: 1,
                        source_line: 1,
                        raw_text: 'Đã qua lâu rồi!',
                        start: 5.0,
                        end: 7.1,
                        cuts: []
                    }
                ]
            };
            
            const matched = window.J.uiApi.applyAiAlignment(mockData);
            const afterTimes = JSON.parse(JSON.stringify(S.project.timing.lineTimes));
            const afterOv = JSON.parse(JSON.stringify(S.project.overrides));
            
            // Test Undo
            document.getElementById('btnUndoEdit').click();
            const undoTimes = JSON.parse(JSON.stringify(S.project.timing.lineTimes));
            const undoOv = JSON.parse(JSON.stringify(S.project.overrides));
            
            return {
                matched,
                afterTimes,
                afterOv,
                undoTimes,
                undoOv,
                beforeTimes,
                beforeOv
            };
        }""")
        
        print("Test Result:")
        print("Matched count:", res["matched"])
        print("Applied Timing lineTimes:", res["afterTimes"])
        print("Applied Overrides cutTime:", res["afterOv"])
        print("Undo Timing lineTimes:", res["undoTimes"])
        print("Undo Overrides cutTime:", res["undoOv"])
        print("Console errors:", errors)
        
        assert res["matched"] == 2, f"Expected 2 lines matched, got {res['matched']}"
        assert res["afterTimes"].get("0") == 1.5, f"Expected line 0 start 1.5, got {res['afterTimes'].get('0')}"
        assert res["afterTimes"].get("1") == 5.0, f"Expected line 1 start 5.0, got {res['afterTimes'].get('1')}"
        # Cut 1 offset = 2.8 - 1.5 = 1.3
        assert "0" in res["afterOv"] and "cutTime" in res["afterOv"]["0"], "Expected cutTime in overrides for line 0"
        cut_offset = res["afterOv"]["0"]["cutTime"].get("1")
        print("Cut 1 offset:", cut_offset)
        assert abs(cut_offset - 1.3) < 0.01, f"Expected cut offset ~1.3, got {cut_offset}"
        
        # Check Undo restored original state
        assert res["undoTimes"] == json_parse_or_empty(res["beforeTimes"]), "Undo did not restore lineTimes!"
        assert res["undoOv"] == json_parse_or_empty(res["beforeOv"]), "Undo did not restore overrides!"
        
        print("ALL FRONTEND VERIFICATION TESTS PASSED SUCCESSFULLY!")
        await browser.close()

def json_parse_or_empty(s):
    import json
    try:
        return json.loads(s)
    except:
        return {}

if __name__ == "__main__":
    asyncio.run(main())
