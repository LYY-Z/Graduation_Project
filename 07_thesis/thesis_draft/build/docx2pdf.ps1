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
    $doc.ExportAsFixedFormat($Out, 17)   # 17 = wdExportFormatPDF
    $pages = $doc.ComputeStatistics(2)   # 2 = wdStatisticPages
    Write-Output "pages=$pages"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
