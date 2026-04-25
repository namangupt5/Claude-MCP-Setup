from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# TODO: Write a tool to read a doc
@mcp.tool(
    name="read_doc",
    description="Reads the contents of a document given its ID.",
)
def read_doc(doc_id: str = Field(description="The ID of the document to read")) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]

# TODO: Write a tool to edit a doc
@mcp.tool(
    name="edit_doc",
    description="Edits the contents of a document given its ID.",
)

def edit_doc(doc_id:str = Field(description="The id of document to edit"),
old_string:str = Field(description="The string to be replaced in the document"),
new_string:str = Field(description="The string to replace the old string with")) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    if old_string not in docs[doc_id]:
        raise ValueError(f"String '{old_string}' not found in document with ID '{doc_id}'.")
    docs[doc_id] = docs[doc_id].replace(old_string, new_string)
    return docs[doc_id]

# TODO: Write a resource to return all doc id's
@mcp.resource(
    "docs://documents",
    mime_type="application/json",
)
def list_docs():
    return list(docs.keys())

# TODO: Write a resource to return the contents of a particular doc
@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="plain/text",
)
def get_doc(doc_id: str):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]

# TODO: Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites a document in markdown format given its ID.",
)
def rewrite_doc_markdown(doc_id: str = Field(description="The ID of the document to rewrite")) -> list[base.Message]:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    prompt = f"""
    Rewrite the following document in markdown format:
    <docID>{doc_id}</docID>

    Add headers, bullet points, and other markdown formatting as appropriate. Feel free to add extra context or explanations as needed.
    Use 'edit_doc' tool to make edits to the document and 'get_doc' resource to get the contents of the document as needed.
    In the end , show the formatted document in your response without any additional commentary.
    """
    
    return [base.Message(role="user", content=prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
