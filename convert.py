import os      # For interacting with the file system (paths, directories)
import sys     # For accessing command-line arguments and exiting
import shutil  # For copying and removing files
import nbformat  # For reading and manipulating Jupyter notebooks
from nbconvert import PythonExporter  # For converting notebooks to Python scripts
import re      # For regular expressions, used to detect Chinese characters

def extract_chinese(text):
    """
    Extract all Chinese character substrings from a given text.

    Args:
        text (str): The text to search.

    Returns:
        list: A list of Chinese character strings found in the text.
    """
    return re.findall(r'[\u4e00-\u9fff]+.*', text)


def extract_rename_and_convert_notebooks(source_folder, destination_folder, base_file):
    """
    Extracts all .ipynb files from a source folder, converts them to Python scripts,
    filters out grader.check lines, flags submissions containing Chinese comments,
    and saves the results.

    Args:
        source_folder (str): Path to folder containing student submissions.
        destination_folder (str): Path to folder where Python scripts will be saved.
        base_file (str): Path to the base notebook (empty assignment).
    """
    # Create the destination folder if it doesn't exist
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        print(f"Created destination folder: {destination_folder}")

    flagged_submissions = {}  # Dictionary to store submissions with Chinese comments

    # Walk through all files in the source folder (including subfolders)
    for dirpath, _, filenames in os.walk(source_folder):
        for filename in filenames:
            if filename.endswith(".ipynb"):  # Process only Jupyter notebooks
                parent_folder_name = os.path.basename(dirpath)
                new_notebook_filename = f"{parent_folder_name}-{filename}"
                source_file_path = os.path.join(dirpath, filename)
                dest_notebook_path = os.path.join(destination_folder, new_notebook_filename)

                try:
                    # Copy notebook to destination folder
                    shutil.copy2(source_file_path, dest_notebook_path)

                    # Read the notebook
                    with open(dest_notebook_path, 'r', encoding='utf-8') as f:
                        nb = nbformat.read(f, as_version=4)

                    code_cells = []  # Store filtered code cells
                    for cell in nb.cells:
                        if cell.cell_type == 'code':
                            # Exclude cells containing grader.check
                            if "grader.check" not in "".join(cell.source):
                                code_cells.append(cell)

                                # Check for Chinese comments in the cell
                                chinese_texts = extract_chinese(cell.source)
                                if chinese_texts:
                                    if new_notebook_filename not in flagged_submissions:
                                        flagged_submissions[new_notebook_filename] = []
                                    flagged_submissions[new_notebook_filename].extend(chinese_texts)

                    # Build a new notebook containing only the filtered code cells
                    code_nb = nbformat.v4.new_notebook(cells=code_cells)
                    python_exporter = PythonExporter()
                    script_body, _ = python_exporter.from_notebook_node(code_nb)

                    # Save as base.py if this is the base notebook
                    if os.path.abspath(source_file_path) == os.path.abspath(base_file):
                        py_filename = os.path.join(destination_folder, "base.py")
                    else:
                        py_filename = os.path.splitext(dest_notebook_path)[0] + ".py"

                    # Write the Python script to file
                    with open(py_filename, 'w', encoding='utf-8') as f:
                        f.write(script_body)

                    # Remove the intermediate copied notebook
                    os.remove(dest_notebook_path)

                except Exception as e:
                    print(f"An error occurred with {source_file_path}: {e}")

    # Save flagged submissions with Chinese comments to a text file
    flagged_file = "flagged_submissions.txt"
    with open(flagged_file, "w", encoding="utf-8") as f:
        if flagged_submissions:
            f.write("Submissions flagged for containing Chinese comments:\n\n")
            for sub, comments in flagged_submissions.items():
                f.write(f"{sub}:\n")
                for comment in comments:
                    f.write(f"    {comment.strip()}\n")
                f.write("\n")
        else:
            f.write("No Chinese comments detected in submissions.\n")

    print(f"\nFlagged submissions report saved to {flagged_file}")


if __name__ == "__main__":
    # Check command-line arguments
    if len(sys.argv) != 3:
        print("Usage: python script.py <source_directory> <destination_directory>")
        sys.exit(1)

    source_directory = sys.argv[1]
    destination_directory = sys.argv[2]
    base_file = os.path.join(source_directory, "base.ipynb")

    # Validate source directory
    if not os.path.isdir(source_directory):
        print(f"Error: Source directory not found at '{source_directory}'")
        sys.exit(1)

    # Validate base notebook
    if not os.path.isfile(base_file):
        print(f"Error: Base file not found at '{base_file}'")
        sys.exit(1)

    # Run the extraction, conversion, and flagging process
    extract_rename_and_convert_notebooks(source_directory, destination_directory, base_file)
    print("\nProcess complete!")
