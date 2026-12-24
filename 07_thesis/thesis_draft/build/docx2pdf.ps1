# 用本机 Word 把 docx 转成 PDF，并（可选）更新域（目录、页码）。
# 用法: powershell -File docx2pdf.ps1 -In <abs docx> -Out <abs pdf> [-UpdateFields]
param(
    [Parameter(Mandatory = $true)][string]$In,
    [Parameter(Mandatory = $true)][string]$Out,
    [switch]$UpdateFields,
    [switch]$Float        # 版面回填与参考文献末页收紧（随后须由调用方还原前置节页眉页脚，再不带 -Float 重跑一次）
)
# 只处理本脚本自己启动的 Word：记下启动前已有的进程号，绝不按进程名结束任何进程
Add-Type -Namespace Native -Name Win -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(System.IntPtr hWnd, out uint pid);'
$preexisting = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$wpid = 0
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($In, $false, (-not $UpdateFields))
    $pidOut = [uint32]0
    [void][Native.Win]::GetWindowThreadProcessId([IntPtr]$doc.ActiveWindow.Hwnd, [ref]$pidOut)
    $wpid = [int]$pidOut
    Write-Output "wordpid=$wpid preexisting=$($preexisting -join ',')"
    if ($UpdateFields) {
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
        $doc.Fields.Update() | Out-Null

        if ($Float) {
        # 版面回填：图或表放不下而整块移到下页、前页留下大空白时，把块后的正文段落提到块前
        $doc.Repaginate()
        $bottom = $doc.Sections.Last.PageSetup.PageHeight - $doc.Sections.Last.PageSetup.BottomMargin
        $lastSec = $doc.Sections.Count
        $blocks = @()                                  # 每项：块起始段、块末尾位置（用 Range 记录，插入后自动平移）
        foreach ($s in $doc.InlineShapes) {
            if ($s.Range.Information(2) -ne $lastSec) { continue }
            $p = $s.Range.Paragraphs.Item(1)
            $cap = $p.Next(1)
            $blocks += ,@($p.Range, $doc.Range($p.Range.Start, $cap.Range.End), 'fig')
        }
        foreach ($t in $doc.Tables) {
            if ($t.Title -like 'data:*:1') {
                $cap = $t.Range.Paragraphs.Item(1).Previous(1)
                $blocks += ,@($cap.Range, $doc.Range($cap.Range.Start, $t.Range.End), 'tbl')
            }
        }
        $blocks = $blocks | Sort-Object { $_[1].Start }
        foreach ($b in $blocks) {
            for ($n = 0; $n -lt 8; $n++) {
                $doc.Repaginate()
                if ($b[1].Text -match '\[\d') { break }       # 块内有文献引用，移动会打乱引用顺序
                $head = $doc.Range($b[1].Start, $b[1].Start)
                $prev = $head.Paragraphs.Item(1).Previous(1)
                if ($null -eq $prev) { break }
                $tail = $doc.Range($prev.Range.End - 1, $prev.Range.End - 1)
                if ($tail.Information(3) -ge $head.Information(3)) { break }
                $gap = $bottom - $tail.Information(6) - 24
                if ($gap -lt 80) { break }                     # 约 2.8 厘米以上的空白才回填
                # 块之后的第一个正文段（跳过表注、空段）
                $q = $doc.Range($b[1].End, $b[1].End).Paragraphs.Item(1)
                while ($q -and ($q.Range.Text.Trim().Length -eq 0 -or $q.Range.Text -match '^\s*注[:：]')) { $q = $q.Next(1) }
                if ($null -eq $q) { break }
                if ($q.OutlineLevel -ne 10 -or $q.Range.Information(12) -or $q.Range.InlineShapes.Count -gt 0) { break }
                $txt = $q.Range.Text.Trim()
                if ($txt -match '^(图|表)\s*\d' -or $q.Format.FirstLineIndent -le 0) { break }
                if ($q.Format.KeepWithNext -ne 0 -and $txt.Length -le 31) { break }    # 图表不越过小标题
                if ($q.Range.Characters.Item(1).Bold -ne 0) { break }                   # 也不越过段首加粗的分项
                $end = $q.Range.End
                $move = $doc.Range($q.Range.Start, $end)
                $at = $doc.Range($b[1].Start, $b[1].Start)
                $at.FormattedText = $move.FormattedText
                $move.Delete() | Out-Null
                # 插入点在块起点时 Range 会把新段并进块内，按插入长度收回起点
                if ($b[1].Start -lt $at.End) { $b[1].Start = $at.End }
                Write-Output "float=$($b[2]) gap=$([int]$gap)pt para=$($txt.Substring(0, [Math]::Min(24, $txt.Length)))"
            }
            # 没有可提前的正文时，图可缩小到不低于 88% 以放进前页
            if ($b[2] -ne 'fig' -or $b[1].Text -match '\[\d') { continue }
            $doc.Repaginate()
            $head = $doc.Range($b[1].Start, $b[1].Start)
            $prev = $head.Paragraphs.Item(1).Previous(1)
            if ($null -eq $prev) { continue }
            $tail = $doc.Range($prev.Range.End - 1, $prev.Range.End - 1)
            if ($tail.Information(3) -ge $head.Information(3)) { continue }
            $pic = $b[1].InlineShapes.Item(1)
            $note = $doc.Range($b[1].End, $b[1].End).Paragraphs.Item(1)
            $extra = 45
            if ($note -and $note.Range.Text -match '^\s*注[:：]') { $extra = 75 }
            $h = [double]$pic.Height; $w = [double]$pic.Width
            $newH = $bottom - $tail.Information(6) - 24 - $extra
            # 表注行数估不准，按估计值起逐步再缩，直到放进前页或到 88% 下限
            $newH = [Math]::Min($newH, $h - 4)
            while ($newH -ge 0.89 * $h) {
                $pic = $b[1].InlineShapes.Item(1)      # 重排后重新取对象
                $pic.Height = [single]$newH; $pic.Width = [single]($w * $newH / $h)
                $doc.Repaginate()
                if ($doc.Range($b[1].Start, $b[1].Start).Information(3) -le $tail.Information(3)) {
                    Write-Output "float=shrink gap=$([int]($newH + $extra))pt para=scale $([Math]::Round($newH / $h, 2))"
                    break
                }
                $pic = $b[1].InlineShapes.Item(1)
                $pic.Height = [single]$h; $pic.Width = [single]$w
                $newH -= 6
            }
        }

        # 参考文献末页只剩一两条时，取消条目的段前段后（1.5 倍行距不变）
        $doc.Repaginate()
        $refs = @()
        foreach ($p in $doc.Sections.Last.Range.Paragraphs) { if ($p.Range.Text -match '^\[\d+\]') { $refs += $p } }
        if ($refs.Count -gt 0) {
            $lastPage = $refs[-1].Range.Information(3)
            $onLast = @($refs | Where-Object { $_.Range.Information(3) -eq $lastPage }).Count
            if ($onLast -le 2) {
                foreach ($p in $refs) { $p.Format.SpaceBefore = 0; $p.Format.SpaceAfter = 0 }
                Write-Output "refs-tight=last page had $onLast"
            }
        }
        }
        foreach ($sr in $doc.StoryRanges) {          # 页眉页脚等区域的域
            $r = $sr
            while ($r) { $r.Fields.Update() | Out-Null; $r = $r.NextStoryRange }
        }
        $doc.Repaginate()
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
        $doc.Save()
    }
    # 检查正文数据表（Title = data:序号:起始行）是否跨页
    $doc.Repaginate()
    foreach ($t in $doc.Tables) {
        if ($t.Title -like 'data:*') {
            # 按单元格遍历：含纵向合并单元格的表不能按行访问
            $first = $t.Range.Cells.Item(1).Range.Information(3)   # 3 = wdActiveEndPageNumber
            foreach ($c in $t.Range.Cells) {
                if ($c.Range.Information(3) -ne $first) {
                    Write-Output "split=$($t.Title) row=$($c.RowIndex)"
                    break
                }
            }
        }
    }
    # 算法框跨页：报告框内第一个落到下一页的行（1 起），由调用方拆成两框并给续框加“（续）”
    foreach ($t in $doc.Tables) {
        if ($t.Title -like 'alg:*') {
            $first = $t.Rows.Item(1).Range.Information(3)
            $i = 0
            foreach ($p in $t.Rows.Item(2).Range.Paragraphs) {
                $i++
                if ($p.Range.Information(3) -ne $first) { Write-Output "split=$($t.Title) para=$i"; break }
            }
        }
    }
    $doc.ExportAsFixedFormat($Out, 17)   # 17 = wdExportFormatPDF
    $pages = $doc.ComputeStatistics(2)   # 2 = wdStatisticPages
    Write-Output "pages=$pages"
    if ($doc.TablesOfContents.Count -gt 0) {
        Write-Output "toc=$($doc.TablesOfContents.Item(1).Range.Paragraphs.Count)"
    }
    $doc.Close($false)
    $doc = $null
}
catch {
    # 出错时必须丢弃改动并以非零码退出，否则 Word 残留并锁住 docx
    Write-Output $_
    if ($doc) { try { $doc.Close($false) } catch {} }
    exit 1
}
finally {
    $own = ($wpid -eq 0) -or ($preexisting -notcontains $wpid)
    if (-not $own) {
        Write-Output "WARN 拿到的是已在运行的 Word（进程号 $wpid），只关闭本脚本打开的文档，不退出它"
    } elseif ($word.Documents.Count -gt 0) {
        # 别的文档被打开到了这个实例里（如用户双击文件）：交还给用户，不退出
        $word.Visible = $true
        $word.DisplayAlerts = -1
        Write-Output "WARN 本实例里还有别的文档，保留 Word（进程号 $wpid）"
        $own = $false
    } else {
        $word.Quit()
    }
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    [GC]::Collect(); [GC]::WaitForPendingFinalizers()
    if ($own -and $wpid -ne 0) {
        for ($i = 0; $i -lt 30 -and (Get-Process -Id $wpid -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 500 }
        $left = Get-Process -Id $wpid -ErrorAction SilentlyContinue
        if ($left -and $left.ProcessName -eq 'WINWORD' -and -not $left.MainWindowTitle) {
            Stop-Process -Id $wpid -Force             # 只按本脚本记下的进程号结束
            Write-Output "WARN Word（进程号 $wpid）未自行退出，已结束该进程"
        }
    }
}
