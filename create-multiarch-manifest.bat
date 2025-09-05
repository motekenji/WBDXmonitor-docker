@echo off
echo Creating multi-architecture manifest for xianyanze/wbdxmonitor:latest
echo.

echo Step 1: Remove existing latest manifest if exists
docker manifest rm xianyanze/wbdxmonitor:latest 2>nul

echo Step 2: Create new multi-architecture manifest
docker manifest create xianyanze/wbdxmonitor:latest ^
  xianyanze/wbdxmonitor:1.8 ^
  xianyanze/wbdxmonitor:1.8-armv7

if %errorlevel% neq 0 (
    echo Error: Failed to create manifest. Trying alternative approach...
    echo.
    
    echo Creating manifest with individual architecture annotations
    docker manifest create xianyanze/wbdxmonitor:latest --amend xianyanze/wbdxmonitor:1.8
    docker manifest annotate xianyanze/wbdxmonitor:latest xianyanze/wbdxmonitor:1.8 --arch amd64 --os linux
    
    docker manifest create xianyanze/wbdxmonitor:latest --amend xianyanze/wbdxmonitor:1.8-armv7
    docker manifest annotate xianyanze/wbdxmonitor:latest xianyanze/wbdxmonitor:1.8-armv7 --arch arm --variant v7 --os linux
)

echo Step 3: Inspect the manifest
docker manifest inspect xianyanze/wbdxmonitor:latest

echo Step 4: Push the multi-architecture manifest
docker manifest push xianyanze/wbdxmonitor:latest

echo.
echo Multi-architecture manifest created and pushed successfully!
echo Now users can pull xianyanze/wbdxmonitor:latest and get the appropriate architecture automatically.
pause