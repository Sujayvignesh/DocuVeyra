
import re
from difflib import SequenceMatcher


SECTION_HEADINGS = {
    "PROFILE",
    "PROFESSIONAL SUMMARY",
    "SUMMARY",
    "OBJECTIVE",
    "TECHNICAL SKILLS",
    "TECH SKILLS",
    "EDUCATION",
    "EXPERIENCE",
    "WORK EXPERIENCE",
    "INTERNSHIPS",
    "INTERNSHIP EXPERIENCE",
    "PROJECTS",
    "CERTIFICATIONS",
    "ACHIEVEMENTS",
    "LANGUAGES",
    "PERSONAL DETAILS",
    "DECLARATION",
}

SKILL_LABELS = {
    "WEB TECHNOLOGIES",
    "TOOLS/FRAMEWORKS",
    "AI/GENERATIVE AI",
    "AI/ML",
    "LANGUAGES",
    "DATABASES",
    "DESIGN",
    "RAG",
}


def normalize_text(text):
    """Normalize text for comparison."""

    text = str(text or "").lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s.+#/-]", "", text)

    return text.strip()


def normalize_sentence(sentence):
    """Normalize a sentence for matching."""

    return normalize_text(sentence)


def split_skill_categories(text):
    """Separate skill category labels from their content."""

    labels = sorted(SKILL_LABELS, key=len, reverse=True)

    for label in labels:
        pattern = re.compile(re.escape(label), re.IGNORECASE)
        text = pattern.sub("\n" + label + "\n", text)

    return text


def split_sentences(text):
    """Split document text into meaningful comparison units."""

    if not text:
        return []

    text = split_skill_categories(text)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    units = []
    current = ""
    in_projects = False

    for line in lines:

        clean_line = line.strip()
        heading = clean_line.upper().rstrip(":").strip()

        # Detect section headings.
        if heading in SECTION_HEADINGS or heading in SKILL_LABELS:

            if current:
                units.append(current.strip())
                current = ""

            units.append(heading)
            in_projects = heading == "PROJECTS"
            continue

        # Detect a new project entry.
        is_project_title = (
            in_projects
            and re.match(r"^[A-Z][^.!?]{2,80}:\s*", clean_line)
            is not None
        )

        # Finish the previous project before starting another.
        if is_project_title and current:
            units.append(current.strip())
            current = ""

        # Join the project title with its description.
        if current:
            current += " " + clean_line
        else:
            current = clean_line

        # Finish a complete sentence or project description.
        if re.search(r"[.!?]$", clean_line):
            units.append(current.strip())
            current = ""

    if current:
        units.append(current.strip())

    return [
        item for item in units
        if item.strip()
    ]


def is_heading_only(text):
    """Check whether text contains only section headings."""

    if not text:
        return True

    items = re.split(r"[\n|]+", str(text))

    for item in items:

        cleaned = item.strip().upper().rstrip(":").strip()

        if not cleaned:
            continue

        if (
            cleaned not in SECTION_HEADINGS
            and cleaned not in SKILL_LABELS
        ):
            return False

    return True


def contains_keyword(text, keywords):
    """Check whether any complete keyword appears in text."""

    text = normalize_text(text)

    return any(
        re.search(
            r"\b" + re.escape(keyword.lower()) + r"\b",
            text
        )
        for keyword in keywords
    )


def project_content_changed(old_text, new_text):
    """Identify major changes between project descriptions."""

    old_text = normalize_text(old_text)
    new_text = normalize_text(new_text)

    project_indicators = {
        "project",
        "system",
        "application",
        "app",
        "dashboard",
        "generator",
        "prototype",
    }

    old_is_project = contains_keyword(
        old_text, project_indicators
    )

    new_is_project = contains_keyword(
        new_text, project_indicators
    )

    if not (old_is_project and new_is_project):
        return False

    old_words = set(re.findall(r"\b[a-z0-9+#]+\b", old_text))
    new_words = set(re.findall(r"\b[a-z0-9+#]+\b", new_text))

    if not old_words or not new_words:
        return False

    common_words = old_words.intersection(new_words)

    similarity = (
        len(common_words)
        / len(old_words.union(new_words))
    )

    return similarity < 0.30



def classify_change(old_sentences, new_sentences):
    """Classify changes using the actual changed content."""

    old_text = normalize_text(" ".join(old_sentences or []))
    new_text = normalize_text(" ".join(new_sentences or []))

    combined_text = old_text + " " + new_text

    # Heading-only changes are Minor.
    if is_heading_only(old_text) and is_heading_only(new_text):
        return {
            "impact": "Minor",
            "priority": "Low",
            "reason": "Only the document section heading changed."
        }

    # Ignore punctuation and very small wording differences.
    similarity = SequenceMatcher(
        None,
        old_text.split(),
        new_text.split(),
        autojunk=False
    ).ratio()

    if old_text and new_text and similarity >= 0.90:
        return {
            "impact": "Minor",
            "priority": "Low",
            "reason": "Only minor wording or formatting differences were detected."
        }

    # Education and qualification changes.
    education_keywords = {
        "bachelor",
        "master",
        "degree",
        "qualification",
        "cgpa",
        "gpa",
        "diploma",
        "graduation",
        "university",
        "college",
    }

    if contains_keyword(combined_text, education_keywords):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Education or qualification details changed."
        }

    # Project-related changes.
    project_keywords = {
        "project",
        "careercompass",
        "medipulse",
        "jarvis",
        "learning management system",
        "restaurant management system",
        "barber shop web app",
        "question paper generator",
    }

    if (
        contains_keyword(combined_text, project_keywords)
        or project_content_changed(old_text, new_text)
    ):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Project information or project descriptions changed."
        }

    # Certification changes.
    certification_keywords = {
        "certification",
        "certified",
        "certificate",
    }

    if contains_keyword(combined_text, certification_keywords):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Certification-related information changed."
        }

    # Internship and employment changes.
    employment_keywords = {
        "internship",
        "intern",
        "employment",
        "company",
        "organization",
        "job title",
    }

    if contains_keyword(combined_text, employment_keywords):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Internship or employment-related information changed."
        }

    # Technical skill changes.
    technical_keywords = {
        "java",
        "python",
        "javascript",
        "sql",
        "html",
        "css",
        "react",
        "spring",
        "fastapi",
        "mysql",
        "mongodb",
        "langchain",
        "generative",
        "deep learning",
        "llm",
        "rag",
        "git",
        "postman",
        "figma",
    }

    if contains_keyword(combined_text, technical_keywords):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Technical skills or technology-related content changed."
        }

    # Numeric and date changes.
    if re.search(r"\d", old_text) or re.search(r"\d", new_text):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Dates, numbers, or measurable details changed."
        }

    return {
        "impact": "Minor",
        "priority": "Low",
        "reason": "The change mainly affects descriptive wording."
    }
    """Classify a document change by its potential impact."""

    old_text = normalize_text(" ".join(old_sentences or []))
    new_text = normalize_text(" ".join(new_sentences or []))

    combined_text = old_text + " " + new_text

    # Heading-only changes are Minor.
    if is_heading_only(old_text) and is_heading_only(new_text):
        return {
            "impact": "Minor",
            "priority": "Low",
            "reason": "Only the document section heading changed."
        }

    # Education and qualification changes.
    education_keywords = {
        "bachelor",
        "master",
        "degree",
        "qualification",
        "cgpa",
        "computer science",
        "engineering",
        "education",
    }

    if contains_keyword(combined_text, education_keywords):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Education, degree, qualification, or academic details changed."
        }

    # Project additions, removals, or modifications.
    project_keywords = {
        "project",
        "system",
        "dashboard",
        "prototype",
        "generator",
        "application",
        "careercompass",
        "medipulse",
        "jarvis",
        "learning management system",
        "restaurant management system",
        "barber shop",
        "question paper generator",
        "lms",
    }

    if (
        project_content_changed(old_text, new_text)
        or contains_keyword(combined_text, project_keywords)
    ):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Project information or project descriptions changed."
        }

    # Certification changes.
    certification_keywords = {
        "certification",
        "certified",
        "certificate",
    }

    if contains_keyword(combined_text, certification_keywords):
        return {
            "impact": "Critical",
            "priority": "High",
            "reason": "Certification-related information changed."
        }

    # Internship and employment changes.
    employment_keywords = {
        "internship",
        "intern",
        "employment",
        "experience",
        "company",
        "organization",
    }

    if contains_keyword(combined_text, employment_keywords):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Internship or employment-related information changed."
        }

    # Technical skill changes.
    technical_keywords = {
        "java",
        "python",
        "javascript",
        "sql",
        "html",
        "css",
        "react",
        "spring",
        "fastapi",
        "mysql",
        "mongodb",
        "langchain",
        "generative",
        "deep learning",
        "llm",
        "rag",
        "git",
        "postman",
        "figma",
    }

    if contains_keyword(combined_text, technical_keywords):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Technical skills or technology-related content changed."
        }

    # Numeric and date changes.
    if re.search(r"\d", old_text) or re.search(r"\d", new_text):
        return {
            "impact": "Moderate",
            "priority": "Medium",
            "reason": "Dates, numbers, or measurable details changed."
        }

    # Default classification.
    return {
        "impact": "Minor",
        "priority": "Low",
        "reason": "The change mainly affects descriptive wording."
    }


def compare_documents(text1, text2):
    """Compare two extracted documents."""

    words1 = normalize_text(text1).split()
    words2 = normalize_text(text2).split()

    word_similarity = SequenceMatcher(
        None,
        words1,
        words2,
        autojunk=False
    ).ratio()

    similarity_percentage = round(
        word_similarity * 100,
        2
    )

    difference_percentage = round(
        100 - similarity_percentage,
        2
    )

    sentences1 = split_sentences(text1)
    sentences2 = split_sentences(text2)

    normalized1 = [
        normalize_sentence(item)
        for item in sentences1
    ]

    normalized2 = [
        normalize_sentence(item)
        for item in sentences2
    ]

    matcher = SequenceMatcher(
        None,
        normalized1,
        normalized2,
        autojunk=False
    )

    added_sentences = []
    removed_sentences = []
    modified_sentences = []
    impact_analysis = []

    def add_impact(change_type, old_items, new_items):

        classification = classify_change(
            old_items,
            new_items
        )

        item = {
            "type": change_type,
            "old": old_items,
            "new": new_items,
            "impact": classification["impact"],
            "priority": classification["priority"],
            "reason": classification["reason"],
        }

        impact_analysis.append(item)

        return item

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        old_items = sentences1[i1:i2]
        new_items = sentences2[j1:j2]

        if tag == "equal":
            continue

        elif tag == "insert":

            for item in new_items:
                added_sentences.append(item)

                add_impact(
                    "Added",
                    [],
                    [item]
                )

        elif tag == "delete":

            for item in old_items:
                removed_sentences.append(item)

                add_impact(
                    "Removed",
                    [item],
                    []
                )

        elif tag == "replace":

            candidates = []

            # Find the most similar old/new sentence pairs.
            for old_index, old_item in enumerate(old_items):

                for new_index, new_item in enumerate(new_items):

                    score = SequenceMatcher(
                        None,
                        normalize_sentence(old_item),
                        normalize_sentence(new_item),
                        autojunk=False
                    ).ratio()

                    if score >= 0.45:
                        candidates.append(
                            (score, old_index, new_index)
                        )

            candidates.sort(
                key=lambda item: item[0],
                reverse=True
            )

            matched_old = set()
            matched_new = set()

            for score, old_index, new_index in candidates:

                if (
                    old_index in matched_old
                    or new_index in matched_new
                ):
                    continue

                matched_old.add(old_index)
                matched_new.add(new_index)

                old_item = old_items[old_index]
                new_item = new_items[new_index]

                change = add_impact(
                    "Modified",
                    [old_item],
                    [new_item]
                )

                modified_sentences.append(change)

            # Remaining old sentences are removals.
            for index, item in enumerate(old_items):

                if index not in matched_old:

                    removed_sentences.append(item)

                    add_impact(
                        "Removed",
                        [item],
                        []
                    )

            # Remaining new sentences are additions.
            for index, item in enumerate(new_items):

                if index not in matched_new:

                    added_sentences.append(item)

                    add_impact(
                        "Added",
                        [],
                        [item]
                    )

    return {
        "similarity_percentage": similarity_percentage,
        "difference_percentage": difference_percentage,

        "added_count": len(added_sentences),
        "removed_count": len(removed_sentences),

        "added_lines": added_sentences,
        "removed_lines": removed_sentences,

        "added_sentences": added_sentences,
        "removed_sentences": removed_sentences,

        "modified_sentences": modified_sentences,
        "impact_analysis": impact_analysis,

        "document1_word_count": len(words1),
        "document2_word_count": len(words2),

        "document1_sentence_count": len(sentences1),
        "document2_sentence_count": len(sentences2),

        "diff": []
    }
