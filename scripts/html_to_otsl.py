from bs4 import BeautifulSoup

def html_to_otsl_tokens(html_string):
    soup = BeautifulSoup(html_string, 'html.parser')
    table = soup.find('table')
    if not table:
        return ['<SOS>', '<EOS>']

    tokens = ['<SOS>', '<table>']
    rows = table.find_all('tr')

    # Tính số cột tối đa
    max_cols = 0
    for tr in rows:
        col_count = 0
        for cell in tr.find_all(['td','th']):
            colspan = int(cell.get('colspan', 1))
            col_count += colspan
        max_cols = max(max_cols, col_count)

    # Nếu không có ô nào (bảng rỗng) thì trả về cấu trúc tối thiểu
    if max_cols == 0:
        tokens.append('<row>')
        tokens.append('</row>')
        tokens.append('</table>')
        tokens.append('<EOS>')
        return tokens

    # Grid đánh dấu ô đã được xử lý
    grid = [[False] * max_cols for _ in range(len(rows))]

    for r_idx, tr in enumerate(rows):
        tokens.append('<row>')
        c_idx = 0
        for cell in tr.find_all(['td', 'th']):
            # Bỏ qua những ô đã bị rowspan chiếm
            while c_idx < max_cols and grid[r_idx][c_idx]:
                tokens.append('<cell>')
                tokens.append('MERGED')
                tokens.append('</cell>')
                c_idx += 1

            if c_idx >= max_cols:
                break

            colspan = int(cell.get('colspan', 1))
            rowspan = int(cell.get('rowspan', 1))

            # Đánh dấu các vị trí bị merge
            for rr in range(r_idx, min(r_idx + rowspan, len(rows))):
                for cc in range(c_idx, min(c_idx + colspan, max_cols)):
                    grid[rr][cc] = True

            text = cell.get_text(strip=True)
            tokens.append('<cell>')
            tokens.append(text)
            tokens.append('</cell>')
            c_idx += colspan

        # Xử lý các ô còn trống ở cuối dòng
        while c_idx < max_cols:
            if not grid[r_idx][c_idx]:
                tokens.append('<cell>')
                tokens.append('')
                tokens.append('</cell>')
            else:
                tokens.append('<cell>')
                tokens.append('MERGED')
                tokens.append('</cell>')
            c_idx += 1

        tokens.append('</row>')

    tokens.append('</table>')
    tokens.append('<EOS>')
    return tokens