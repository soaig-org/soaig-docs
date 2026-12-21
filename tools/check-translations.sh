#!/bin/sh
# Every English page of docs/ (page.md) has its translations (page.<locale>.md) and, given a
# base revision (pull request), an English page changed since then has them changed too.
#
# Usage: tools/check-translations.sh [base revision]

locales="fr"
status=0

error() {
    echo "::error file=$1::$2"
    status=1
}

pages=$(find docs -name '*.md' | sort)
for locale in $locales; do
    pages=$(printf '%s\n' "$pages" | grep -v "\.$locale\.md$")
done

changed=""
if [ -n "$1" ]; then
    changed=$(git diff --name-only "$1"...HEAD -- docs) || exit 1
fi

for page in $pages; do
    for locale in $locales; do
        translation="${page%.md}.$locale.md"
        if [ ! -f "$translation" ]; then
            error "$page" "No translation: add $translation"
        elif printf '%s\n' "$changed" | grep -qxF "$page" \
            && ! printf '%s\n' "$changed" | grep -qxF "$translation"; then
            error "$page" "Changed without its translation $translation"
        fi
    done
done
exit $status
