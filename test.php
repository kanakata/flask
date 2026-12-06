<?php

$files = glob(__DIR__ . "/apps/shop-app/templates/components/utils/*.php");

foreach($files as $file){
    rename($file, str_replace(".blade.php", ".html", $file));
}