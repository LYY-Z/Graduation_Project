# 用本机 Word 把 docx 转成 PDF，并（可选）更新域（目录、页码）。
# 用法: powershell -File docx2pdf.ps1 -In <abs docx> -Out <abs pdf> [-UpdateFields]
param(
    [Parameter(Mandatory = $true)][string]$In,
    [Parameter(Mandatory = $true)][string]$Out,
    [switch]$UpdateFields
)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($In, $false, (-not $UpdateFields))
    if ($UpdateFields) {
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
        $doc.Fields.Update() | Out-Null
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
        $doc.Save()
    }
    # 检查正文数据表（Title = data:序号:起始行）是否跨页
    $doc.Repaginate()
    foreach ($t in $doc.Tables) {
        if ($t.Title -like 'data:*') {
            $first = $t.Rows.Item(1).Range.Information(3)   # 3 = wdActiveEndPageNumber
            for ($i = 2; $i -le $t.Rows.Count; $i++) {
                if ($t.Rows.Item($i).Range.Information(3) -ne $first) {
                    Write-Output "split=$($t.Title) row=$i"
                    break
                }
            }
        }
    }
    $doc.ExportAsFixedFormat($Out, 17)   # 17 = wdExportFormatPDF
    $pages = $doc.ComputeStatistics(2)   # 2 = wdStatisticPages
    Write-Output "pages=$pages"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
