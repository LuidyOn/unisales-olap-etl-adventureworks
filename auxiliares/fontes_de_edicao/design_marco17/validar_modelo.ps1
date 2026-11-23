# Validador somente leitura do modelo aberto no Power BI Desktop (TOM + consultas DAX).
# Salvo em UTF-8 com BOM: sem ele, o Windows PowerShell 5.1 le o arquivo como ANSI e corrompe os acentos das medidas.
param(
    [Parameter(Mandatory=$true)][string]$RuntimeBin,
    [Parameter(Mandatory=$true)][int]$Port,
    [Parameter(Mandatory=$true)][string]$OutputFile,
    [string]$TmdlOutputFolder,
    [switch]$AddPresentationMeasures
)
$ErrorActionPreference = 'Stop'
foreach ($library in @('Microsoft.PowerBI.Amo.Core.dll','Microsoft.PowerBI.Tabular.dll','Microsoft.PowerBI.AdomdClient.dll')) {
    [void][System.Reflection.Assembly]::LoadFrom((Join-Path $RuntimeBin $library))
}
$server = New-Object Microsoft.AnalysisServices.Tabular.Server
$server.Connect("localhost:$Port")
if ($server.Databases.Count -ne 1) { throw 'Expected exactly one database in selected Desktop instance' }
$database = $server.Databases[0]
$model = $database.Model
$previousMeasures = @($model.Tables | ForEach-Object { $tableName=$_.Name; $_.Measures | ForEach-Object { [ordered]@{table=$tableName;name=$_.Name;expression=$_.Expression;formatString=$_.FormatString;state=[string]$_.State} } })
if ($AddPresentationMeasures) {
    $definitions = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'medidas_de_apresentacao.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $sales = $model.Tables.Find('fact_sales')
    foreach ($definition in $definitions) {
        $measure = $sales.Measures.Find($definition.name)
        if ($null -eq $measure) { $measure = New-Object Microsoft.AnalysisServices.Tabular.Measure; $measure.Name = $definition.name; $sales.Measures.Add($measure) }
        $measure.Expression = $definition.expression
        $measure.FormatString = $definition.formatString
        $measure.DisplayFolder = '4. Apresentação · Marco 17'
        $measure.Description = 'Medida auxiliar de apresentação; não substitui nenhum KPI oficial.'
        $sourcePath = Join-Path $PSScriptRoot '..\powerbi\dashboard_adventureworks.SemanticModel\definition\tables\fact_sales.tmdl'
        $sourceText = Get-Content -LiteralPath $sourcePath -Raw -Encoding UTF8
        $measurePattern = "(?s)measure '" + [regex]::Escape($definition.name) + "' =.*?lineageTag: ([0-9a-f-]{36})"
        $lineageMatch = [regex]::Match($sourceText,$measurePattern)
        if ($lineageMatch.Success) { $measure.LineageTag = $lineageMatch.Groups[1].Value }
    }
    $model.SaveChanges()
}
$connection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$connection.ConnectionString = "Data Source=localhost:$Port;Initial Catalog=$($database.Name)"
$connection.Open()
$queries = [ordered]@{}
function Invoke-Query([string]$Name,[string]$Dax) {
    $command = $connection.CreateCommand(); $command.CommandText = $Dax
    $reader = $command.ExecuteReader(); $rows = @()
    while ($reader.Read()) {
        $row = [ordered]@{}
        for ($index=0; $index -lt $reader.FieldCount; $index++) {
            $value=$reader.GetValue($index)
            if ($value -is [DBNull]) { $value=$null }
            elseif ($value -is [DateTime]) { $value=$value.ToString('s') }
            $row[$reader.GetName($index)]=$value
        }
        $rows += $row
    }
    $reader.Close(); $command.Dispose()
    $script:queries[$Name] = [ordered]@{dax=$Dax;rows=$rows}
}
$contexts = [ordered]@{
    todos='';
    '2023'='TREATAS({2023},dim_date[year])';
    '2024'='TREATAS({2024},dim_date[year])';
    loja='TREATAS({"Loja"},dim_customer[customer_type])';
    pessoa='TREATAS({"Pessoa"},dim_customer[customer_type])';
    europe='TREATAS({"Europe"},dim_territory[territory_group])';
    pacific='TREATAS({"Pacific"},dim_territory[territory_group])';
    bikes='TREATAS({"Bikes"},dim_product[category_name])';
    '2024_europe_loja'='TREATAS({2024},dim_date[year]),TREATAS({"Europe"},dim_territory[territory_group]),TREATAS({"Loja"},dim_customer[customer_type])';
    '2023_pacific_pessoa_bikes'='TREATAS({2023},dim_date[year]),TREATAS({"Pacific"},dim_territory[territory_group]),TREATAS({"Pessoa"},dim_customer[customer_type]),TREATAS({"Bikes"},dim_product[category_name])';
    '2024_components_loja'='TREATAS({2024},dim_date[year]),TREATAS({"Components"},dim_product[category_name]),TREATAS({"Loja"},dim_customer[customer_type])'
}
foreach ($context in $contexts.GetEnumerator()) {
    $tail = if ($context.Value) { ','+$context.Value } else { '' }
    Invoke-Query ($context.Key+'/totais') ('EVALUATE CALCULATETABLE(ROW("receita",[Receita Líquida],"pedidos",[Total de Pedidos],"unidades",[Itens Vendidos],"ticket",[Ticket Médio],"desconto",[Desconto Total],"clientes",[Clientes Distintos],"taxa_desconto",[Taxa de Desconto],"top5",[Participação dos 5 Maiores Produtos],"crescimento2024",CALCULATE([Crescimento Anual da Receita],REMOVEFILTERS(dim_date),dim_date[year]=2024))'+$tail+')')
    Invoke-Query ($context.Key+'/categorias') ('EVALUATE CALCULATETABLE(SUMMARIZECOLUMNS(dim_product[category_name],"receita",[Receita Líquida],"participacao",[Participação na Receita (Categoria)])'+$tail+') ORDER BY [receita] DESC')
    Invoke-Query ($context.Key+'/territorios') ('EVALUATE CALCULATETABLE(SUMMARIZECOLUMNS(dim_territory[territory_name],"receita",[Receita Líquida],"participacao",[Participação na Receita (Território)])'+$tail+') ORDER BY [receita] DESC')
}
Invoke-Query 'anual' 'EVALUATE SUMMARIZECOLUMNS(dim_date[year],"meses",[Meses com Venda],"receita",[Receita Líquida],"pedidos",[Total de Pedidos],"ticket",[Ticket Médio],"crescimento",[Crescimento Anual da Receita]) ORDER BY dim_date[year]'
Invoke-Query 'clientes' 'EVALUATE SUMMARIZECOLUMNS(dim_customer[customer_type],"clientes",[Clientes Distintos],"receita",[Receita Líquida],"pedidos",[Total de Pedidos],"ticket",[Ticket Médio])'
Invoke-Query 'grupos' 'EVALUATE SUMMARIZECOLUMNS(dim_territory[territory_group],"receita",[Receita Líquida],"participacao",[Participação na Receita (Território)])'
Invoke-Query 'mensal' 'EVALUATE SUMMARIZECOLUMNS(dim_date[InicioMes],"receita",[Receita Líquida],"pedidos",[Total de Pedidos]) ORDER BY dim_date[InicioMes]'
Invoke-Query 'junho2025_dias' 'EVALUATE CALCULATETABLE(SUMMARIZECOLUMNS(dim_date[full_date],"receita",[Receita Líquida],"pedidos",[Total de Pedidos]),dim_date[year]=2025,dim_date[month]=6) ORDER BY dim_date[full_date]'
Invoke-Query 'junho2025_perfil' 'EVALUATE CALCULATETABLE(SUMMARIZECOLUMNS(dim_customer[customer_type],dim_product[category_name],"receita",[Receita Líquida],"pedidos",[Total de Pedidos]),dim_date[year]=2025,dim_date[month]=6)'
Invoke-Query 'contagens' 'EVALUATE ROW("fact_sales",COUNTROWS(fact_sales),"dim_date",COUNTROWS(dim_date),"dim_product",COUNTROWS(dim_product),"dim_customer",COUNTROWS(dim_customer),"dim_territory",COUNTROWS(dim_territory),"etl_control",COUNTROWS(etl_control),"inicio",MIN(dim_date[full_date]),"fim",MAX(dim_date[full_date]))'
if ($model.Tables.Find('fact_sales').Measures.Find('Variação do Ticket 2024 × 2023')) {
    foreach ($context in $contexts.GetEnumerator()) {
        $tail = if ($context.Value) { ','+$context.Value } else { '' }
        Invoke-Query ($context.Key+'/apresentacao') ('EVALUATE CALCULATETABLE(ROW("delta_ticket",[Variação do Ticket 2024 × 2023],"bikes",[Participação de Bikes no Recorte],"clientes_loja",[Clientes Loja no Recorte],"clientes_pessoa",[Clientes Pessoa no Recorte],"receita_loja_pct",[Receita Loja no Recorte (%)],"receita_pessoa_pct",[Receita Pessoa no Recorte (%)])'+$tail+')')
    }
    Invoke-Query 'accessories/apresentacao' 'EVALUATE CALCULATETABLE(ROW("bikes",[Participação de Bikes no Recorte],"top5",[Participação dos 5 Maiores Produtos],"desconto",[Desconto Total],"taxa",[Taxa de Desconto]),dim_product[category_name]="Accessories")'
}
$result = [ordered]@{
    collectedAt=(Get-Date).ToString('o');port=$Port;database=$database.Name;
    measures=@($model.Tables | ForEach-Object { $tableName=$_.Name; $_.Measures | ForEach-Object { [ordered]@{table=$tableName;name=$_.Name;expression=$_.Expression;formatString=$_.FormatString;state=[string]$_.State} } });
    partitions=@($model.Tables | ForEach-Object { $tableName=$_.Name; $_.Partitions | ForEach-Object { [ordered]@{table=$tableName;name=$_.Name;mode=[string]$_.Mode;state=[string]$_.State} } });
    relationships=@($model.Relationships | ForEach-Object { [ordered]@{name=$_.Name;active=$_.IsActive;direction=[string]$_.CrossFilteringBehavior} });
    queries=$queries
}
$result | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $OutputFile -Encoding UTF8
if ($TmdlOutputFolder) { [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::SerializeDatabaseToFolder($database,$TmdlOutputFolder) }
$connection.Close(); $server.Disconnect()
Write-Output "Consultas registradas: $($queries.Count); medidas: $($result.measures.Count); saída: $OutputFile"
