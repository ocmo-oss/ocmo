import { describe, expect, it, vi } from "vitest";
import { api } from "../../api/client";
import { transformatorsApi } from "../../api/transformators";
import { withTransformatorNames } from "../configEditorSchema";
import {
  parseCodeProblems,
  TRANSFORMATOR_NAME_PATTERN,
} from "../transformator";

describe("transformator helpers", () => {
  it("reads line numbers from validation messages", () => {
    expect(
      parseCodeProblems(
        "Line 2: Import of 'subprocess' is not allowed\nToo large",
      ),
    ).toEqual([
      { line: 2, message: "Import of 'subprocess' is not allowed" },
      { line: null, message: "Too large" },
    ]);
  });

  it("accepts the names the API accepts", () => {
    expect(TRANSFORMATOR_NAME_PATTERN.test("fix-encoding_2")).toBe(true);
    for (const name of ["_reserved", "a b", "a/b", "", "~new"]) {
      expect(TRANSFORMATOR_NAME_PATTERN.test(name)).toBe(false);
    }
  });

  it("posts a test run to the ~test/ route", () => {
    const post = vi.spyOn(api, "post").mockResolvedValue(undefined);
    const payload = { code: "return config", config: "a: 1", context: "" };
    void transformatorsApi.test("ns", "fix-encoding", payload);
    expect(post).toHaveBeenCalledWith(
      "/ns/ns/~transformator/fix-encoding/~test/",
      payload,
    );
    post.mockRestore();
  });

  it("offers names for _ocmo.transformators", () => {
    const schema = { properties: { transformators: { type: "array" } } };
    expect(withTransformatorNames(schema, ["fix"])).toEqual({
      properties: {
        transformators: {
          type: "array",
          items: { type: "string", enum: ["fix"] },
        },
      },
    });
    expect(withTransformatorNames(schema, [])).toBe(schema);
  });
});
