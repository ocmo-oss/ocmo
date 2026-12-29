/** Shown above the editor; the user writes only the body. */
export const TRANSFORMATOR_HEADER = "def transform(config, context):";

export const TRANSFORMATOR_STUB = `# Runs during resolve: after parameters and extend, before render and cast.
# Change the data and return it, or raise an exception to stop the resolve:
#     raise ValueError("replicas must be at least 1")
# The message is shown to whoever resolves, so keep secret values out of it.
#
# config   The config data without _ocmo, usually a dict (any YAML value
#          is possible). Secret parameters are already substituted in it.
#
# context  Read-only information about the resolve:
#   context["namespace"]          namespace name
#   context["config"]["path"]     config path, e.g. "apps/api/prod"
#   context["config"]["name"]     last segment of the path
#   context["config"]["version"]  version number being resolved
#   context["config"]["tag"]      requested version or tag, e.g. "stable"
#   context["metadata"]           the _ocmo block, before parameter substitution
#   context["parameters"]         parameter values, without secret ones
#
# You can:
#   - add, change and remove values; restructure the data
#   - validate it and raise to reject the config
#   - define helper functions
#   - import: re, string, textwrap, difflib, fnmatch, shlex, unicodedata, html,
#     json, csv, tomllib, configparser, base64, binascii, math, decimal,
#     fractions, statistics, datetime, calendar, copy, collections, itertools,
#     functools, operator, urllib.parse, ipaddress, hashlib, hmac, uuid, io
#     (some of them expose only a safe subset)
#   - import os for path strings only: os.sep and os.path.join, split,
#     splitext, basename, dirname, normpath, commonpath, isabs, relpath
#   - debug with print(); the Test button shows the output, resolves drop it
#
# You cannot:
#   - use the network, files, environment variables or processes
#   - define classes, or use async, yield or global
#   - use names starting with "_"
#   - call eval, exec, compile, open, input, getattr or setattr
#   - return None, or values YAML cannot hold (e.g. custom objects)
#
# Results are cached: do not rely on the current time or randomness.

return config
`;

/** Starting data of the Test dialog. */
export const TRANSFORMATOR_TEST_CONFIG = `# Dummy config passed as "config"
name: api
replicas: 2
`;

export const TRANSFORMATOR_TEST_CONTEXT = `# Optional; everything here has a default
# config:
#   path: apps/api/prod
#   version: 1
#   tag: stable
# parameters:
#   env: prod
# metadata:        # the _ocmo block
#   cast:
#     format: json
`;

export const TRANSFORMATOR_NAME_PATTERN = /^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$/;

export interface CodeProblem {
  /** 1-based line of the body, when the server reported one. */
  line: number | null;
  message: string;
}

/** Split the API validation detail (one ``Line N: message`` per row). */
export function parseCodeProblems(detail: string): CodeProblem[] {
  return detail
    .split("\n")
    .filter(Boolean)
    .map((row) => {
      const match = /^Line (\d+): (.*)$/.exec(row);
      return match
        ? { line: Number(match[1]), message: match[2] }
        : { line: null, message: row };
    });
}
