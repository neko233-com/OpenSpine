# Actual two-instance Windows x64 native offscreen Dev package probe.
# Run only exact cross/host-built reviewed PE files. No visible HWND or user project.
param([Parameter(Mandatory)][string]$DevExe,[Parameter(Mandatory)][string]$DevSha256,[Parameter(Mandatory)][string]$ReleaseExe,[Parameter(Mandatory)][string]$ReleaseSha256)
$ErrorActionPreference='Stop';if(-not $IsWindows){throw 'Native Windows required'}
$env:CWANG='0'
$dev=(Resolve-Path -LiteralPath $DevExe).ProviderPath;$release=(Resolve-Path -LiteralPath $ReleaseExe).ProviderPath
foreach($pair in @(@($dev,$DevSha256),@($release,$ReleaseSha256))){if((Get-FileHash -LiteralPath $pair[0] -Algorithm SHA256).Hash.ToLower() -ne $pair[1].ToLower()){throw 'PE hash mismatch'}}
$parent=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath;$root=Join-Path $parent ('openspine-win-offscreen-'+[guid]::NewGuid().ToString('N'))
$sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
function NewPrivate([string]$path){
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($sid);$acl.SetAccessRuleProtection($true,$false)
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
    [IO.FileSystemAclExtensions]::CreateDirectory($acl,$path)|Out-Null
    if(-not (Get-Acl -LiteralPath $path).AreAccessRulesProtected){throw 'private root ACL mismatch'}
}
function Ref($f){@{frame=$f.frame;fingerprint=$f.fingerprint}}
function Request($session,[string]$op,$fields=@{}){
    $req=@{instance=$session.id;token=$session.token;op=$op};foreach($key in $fields.Keys){$req[$key]=$fields[$key]}
    $raw=[Text.Encoding]::UTF8.GetBytes(($req|ConvertTo-Json -Compress -Depth 8)+"`n");if($raw.Length -gt 4096){throw 'request cap'}
    $client=[Net.Sockets.TcpClient]::new();try{
        $client.Connect('127.0.0.1',$session.port);$stream=$client.GetStream();$stream.ReadTimeout=4000;$stream.WriteTimeout=4000;$stream.Write($raw,0,$raw.Length)
        $result=[IO.MemoryStream]::new();$buf=[byte[]]::new(4096)
        try{while($true){$n=$stream.Read($buf,0,$buf.Length);if($n -le 0){throw 'truncated frame'};$result.Write($buf,0,$n);if($result.Length -gt 2100000){throw 'response cap'};if($buf[$n-1] -eq 10){break}}
            return ([Text.Encoding]::UTF8.GetString($result.ToArray())|ConvertFrom-Json -AsHashtable)
        }finally{$result.Dispose()}
    }finally{$client.Dispose()}
}
function Inspect($s){$f=Request $s 'inspect';if(-not $f.ok -or -not $f.verifiedCapture){throw 'inspect failed'};return $f}
function Context($f){return ($f.context|ConvertFrom-Json -AsHashtable)}
function Action($s,$f,[string]$id,[string]$kind='activate',$value=$null){
    $candidates=@($f.controls|Where-Object {$_.id -eq $id}|Sort-Object -Property x -Descending)
    if($candidates.Count -lt 1){throw ('missing control '+$id)}
    foreach($c in $candidates){$fields=Ref $f;$fields.id=$id;$fields.ordinal=$c.ordinal;if($kind -ne 'activate'){$fields.action=$kind};if($kind -eq 'set-value' -or $kind -eq 'set-text'){$fields.value=$value};$reply=Request $s 'action' $fields
        if($reply.ok){return ($reply.data|ConvertFrom-Json -AsHashtable)};if($reply.code -notin @('occluded-control','outside-control','control-occluded')){throw ('action failed '+$id+' '+$reply.code)}
    };throw 'no interactable occurrence'
}
$children=@()
function StartDev([string]$id){
    $run=Join-Path $root $id;NewPrivate $run;foreach($n in @('data','cache','tmp')){NewPrivate (Join-Path $run $n)}
    $font=Join-Path (Split-Path -Parent $dev) 'fonts/NotoSansSC-Regular.ttf'
    $pins=Get-Content -LiteralPath (Join-Path $PSScriptRoot '../profiles/StockWindows.json') -Raw | ConvertFrom-Json
    if((Get-FileHash -LiteralPath $font).Hash -ne $pins.font){throw 'pinned Dev font missing or changed'}
    NewPrivate (Join-Path $run 'fonts')
    Copy-Item -LiteralPath $font -Destination (Join-Path $run 'fonts')
    $token=[Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)).ToLower();$tokenPath=Join-Path $run 'token';[IO.File]::WriteAllText($tokenPath,$token,[Text.Encoding]::ASCII)
    $out=Join-Path $run 'out.txt';$err=Join-Path $run 'err.txt';$environment=@{WANG_SANDBOX=$run;TEMP=(Join-Path $run 'tmp');TMP=(Join-Path $run 'tmp');XDG_DATA_HOME=(Join-Path $run 'data');XDG_CACHE_HOME=(Join-Path $run 'cache')}
    $p=Start-Process -FilePath $dev -ArgumentList @('--session-root',('"'+$run+'"'),'--instance',$id,'--address','127.0.0.1:0','--offscreen') -WorkingDirectory $run -WindowStyle Hidden -PassThru -RedirectStandardOutput $out -RedirectStandardError $err -Environment $environment
    $script:children+=,$p
    $ready=Join-Path $run 'ready.json';$until=[DateTime]::UtcNow.AddSeconds(15)
    while(-not(Test-Path -LiteralPath $ready)){$p.Refresh();if($p.HasExited){throw ('Dev exited before ready: '+$p.ExitCode+' '+(Get-Content -LiteralPath $out -Raw)+' '+(Get-Content -LiteralPath $err -Raw))};if([DateTime]::UtcNow -gt $until){throw 'Dev ready timeout'};Start-Sleep -Milliseconds 50}
    $d=Get-Content -LiteralPath $ready -Raw|ConvertFrom-Json -AsHashtable;if($d.schema -ne 'openspine-dev/v1' -or $d.instance -ne $id -or $d.surface -ne 'offscreen' -or $d.backend -ne 'cpu' -or $d.address -notmatch '^127\.0\.0\.1:([1-9][0-9]{0,4})$'){throw 'invalid ready receipt'}
    $port=[int]$Matches[1];if($port -gt 65535){throw 'invalid port'};return @{run=$run;id=$id;token=$token;port=$port;process=$p}
}
function Capture($s){
    $f=Inspect $s;$fields=Ref $f;$fields.verified=$true;$r=Request $s 'capture' $fields
    if(-not $r.ok -or $r.captureReceipt.schema -ne 'wang-gui-capture/v1' -or $r.captureReceipt.frame -ne $f.frame -or $r.captureReceipt.fingerprint -ne $f.fingerprint){throw 'capture receipt mismatch'}
    $c=$r.captureReceipt;if($c.name -notmatch '^Capture[0-9]+\.bmp$' -or $c.width -ne 1280 -or $c.height -ne 800){throw 'invalid capture name or dimensions'}
    $path=Join-Path $s.run $c.name;$st=Get-Item -LiteralPath $path;if($st.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint) -or $st.Length -ne $c.byteLength -or $st.Length -ne (54+1280*800*4)){throw 'capture size or type mismatch'}
    $raw=[IO.File]::ReadAllBytes($path);if($raw[0] -ne 66 -or $raw[1] -ne 77 -or [BitConverter]::ToInt32($raw,18) -ne 1280 -or [BitConverter]::ToInt32($raw,22) -ne 800){throw 'invalid BMP header'}
    return (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLower()
}
function ExitProbe([string]$exe,[string[]]$argv,[int]$code){if($argv.Count -lt 1 -or -not $argv[0].StartsWith('--')){throw 'boundary argv invalid'};$p=Start-Process -FilePath $exe -ArgumentList $argv -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $root 'boundary-out.txt') -RedirectStandardError (Join-Path $root 'boundary-err.txt');try{if(-not $p.WaitForExit(8000)){$p.Kill();$p.WaitForExit();throw 'boundary timeout'};$p.Refresh();if($p.ExitCode -ne $code){throw 'boundary exit mismatch'};Write-Output ('boundary '+($argv -join ' ')+' exit='+$p.ExitCode)}finally{$p.Dispose()}}
NewPrivate $root
try{
    ExitProbe $release @('--help') 0;foreach($flag in @('--offscreen','--agent','--capture','--session-root','--address')){ExitProbe $release @($flag) 2}
    ExitProbe $dev @('--session-root','dummy','--instance','probe','--address','127.0.0.1:0') 2
    $a=StartDev 'SessionA';$b=StartDev 'SessionB';if($a.port -eq $b.port -or $a.token -eq $b.token){throw 'instance isolation mismatch'}
    $fa=Inspect $a;$fb=Inspect $b;$before=(Context $fa).modelSha256;if($before -ne (Context $fb).modelSha256){throw 'model initial mismatch'}
    $bad=Request $b 'inspect' @{token=$a.token};if($bad.ok -or $bad.code -ne 'unauthorized'){throw 'cross-instance auth failed'}
    $tree=Request $a 'query' @{role='treeitem';limit=16};if(-not $tree.ok){throw 'tree query failed'};$rootRow=@($tree.controls|Where-Object {$_.id -eq 'bone:0'})[0];$leaf=@($tree.controls|Where-Object {$_.id -eq 'bone:1'})[0];if($leaf.label -ne 'Wing'){throw 'missing real semantic leaf'}
    $fields=Ref $tree;$fields.id='bone:0';$fields.ordinal=$rootRow.ordinal;$links=Request $a 'children' $fields;if(-not $links.ok -or -not @($links.controls|Where-Object {$_.id -eq 'bone:1'}).Count){throw 'hierarchy link missing'}
    $amb=Ref $fa;$amb.id='bone:1';$bad=Request $a 'action' $amb;if($bad.ok -or $bad.code -ne 'ambiguous-control'){throw 'duplicate ordinal guard failed'}
    $search=Action $a $fa 'treeSearch' 'set-text' 'Wing';if($search.treeSearchSha256 -ne [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes('Wing'))).ToLower()){throw 'search digest mismatch'}
    $null=Action $a (Inspect $a) 'treeSearch' 'set-text' '';if((Action $a (Inspect $a) 'bone:1').selectedBone -ne 'Wing'){throw 'selection failed'}
    $null=Action $a (Inspect $a) 'animate';$key=Action $a (Inspect $a) 'timeline' 'set-value' 500000;if(-not $key.currentKey -or $key.time -ne 0.5){throw 'numeric timeline failed'}
    $toggle=Action $a (Inspect $a) 'timelineSnap' 'toggle';if(-not $toggle.timelineSnap){throw 'snap toggle failed'}
    $edit=Action $a (Inspect $a) 'rotation+';if(-not $edit.dirty -or $edit.modelSha256 -eq $before){throw 'edit failed'}
    $undo=Action $a (Inspect $a) 'undo';if($undo.dirty -or $undo.modelSha256 -ne $before -or (Context (Inspect $b)).modelSha256 -ne $before){throw 'Undo/isolation failed'}
    $stale=Ref $fa;$stale.verified=$true;$bad=Request $a 'capture' $stale;if($bad.ok -or $bad.code -ne 'stale-frame'){throw 'stale capture admission failed'}
    $shaA=Capture $a;$shaB=Capture $b;if($shaA -eq $shaB){throw 'distinct stage frame hash expected'}
    foreach($s in @($a,$b)){$f=Inspect $s;$closed=Request $s 'close' (Ref $f);if(-not $closed.ok -or -not $s.process.WaitForExit(8000)){throw 'owned close failed'};$s.process.Refresh();if($s.process.ExitCode -ne 0){throw 'owned close exit failed'}}
    @{ok=$true;nativeWindows=$true;offscreen=$true;releaseBoundary='pass';semanticTree='pass';typedSearchSliderToggle='pass';editUndo='pass';secondInstance='unchanged';captureA=$shaA;captureB=$shaB;bothClosed=$true}|ConvertTo-Json -Compress
}finally{
    foreach($p in $children){try{$p.Refresh();if(-not $p.HasExited){$p.Kill();$p.WaitForExit()}}finally{$p.Dispose()}}
    $resolved=(Resolve-Path -LiteralPath $root).ProviderPath;if($resolved -ne $root -or (Get-Item -LiteralPath $root).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){throw 'cleanup scope mismatch'}
    if(Get-ChildItem -LiteralPath $root -Force -Recurse|Where-Object{$_.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)}|Select-Object -First 1){throw 'reparse remained; refuse recursive cleanup'}
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
