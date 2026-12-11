@echo off
rem The build path of the handover copy on Windows. The tests are not in this copy. Keep in step with build.sh.
rem
rem   build.cmd                      compile and build build\obi2pbi.jar, build\kb-extract.jar and build\table-lineage.jar
rem   build.cmd skills               copy each folder of skills\ unchanged to .agents\skills\ and .claude\skills\
rem                                  (the agent and its skills are edited only under skills\)
setlocal enabledelayedexpansion
cd /d "%~dp0"

set MAIN_OUT=build\classes\main
set JAR=build\obi2pbi.jar
set LINEAGE_OUT=build\classes\table-lineage
set LINEAGE_JAR=build\table-lineage.jar
set EXTRACT_OUT=build\classes\kb-extract
set EXTRACT_JAR=build\kb-extract.jar

set ACTION=%1
if "%ACTION%"=="" set ACTION=build

if "%ACTION%"=="build" goto build
if "%ACTION%"=="skills" goto skills
echo usage: build.cmd [build ^| skills] 1>&2
exit /b 2

:compile
if exist build\classes rmdir /s /q build\classes
if exist %JAR% del %JAR%
if exist %LINEAGE_JAR% del %LINEAGE_JAR%
if exist %EXTRACT_JAR% del %EXTRACT_JAR%
mkdir %MAIN_OUT%
mkdir %LINEAGE_OUT%
mkdir %EXTRACT_OUT%
rem javac reads backslashes in an argument file as escapes, so the paths are written with forward slashes.
if exist build\main-sources.txt del build\main-sources.txt
for /r src\main\java %%f in (*.java) do (
    set "P=%%f"
    echo "!P:\=/!">> build\main-sources.txt
)
javac --release 11 -encoding UTF-8 -Xlint:all -Werror -d %MAIN_OUT% @build\main-sources.txt || exit /b 1
jar --create --file %JAR% --main-class obi2pbi.cli.Main -C %MAIN_OUT% . || exit /b 1
rem The table-lineage handout is a jar of its own: javac compiles its entry point and only the classes it uses.
javac --release 11 -encoding UTF-8 -Xlint:all -Werror -sourcepath src/main/java -d %LINEAGE_OUT% src/main/java/obi2pbi/cli/TableLineageMain.java || exit /b 1
jar --create --file %LINEAGE_JAR% --main-class obi2pbi.cli.TableLineageMain -C %LINEAGE_OUT% . || exit /b 1
rem The extractor alone, likewise: what builds a Knowledge Base, without the other commands.
javac --release 11 -encoding UTF-8 -Xlint:all -Werror -sourcepath src/main/java -d %EXTRACT_OUT% src/main/java/obi2pbi/cli/KbExtractMain.java || exit /b 1
jar --create --file %EXTRACT_JAR% --main-class obi2pbi.cli.KbExtractMain -C %EXTRACT_OUT% . || exit /b 1
exit /b 0

:build
call :compile || exit /b 1
echo built %JAR%, %EXTRACT_JAR% and %LINEAGE_JAR%
exit /b 0

:skills
for /d %%d in (skills\*) do (
    set "NAME=%%~nxd"
    for %%c in (.agents\skills .claude\skills) do (
        if exist "%%c\!NAME!" rmdir /s /q "%%c\!NAME!"
        xcopy /e /i /q /y "%%d" "%%c\!NAME!" >nul || exit /b 1
    )
    echo copied skills\!NAME!
)
exit /b 0
