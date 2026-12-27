#!/usr/bin/env python3
"""mycurl - a small curl-like HTTP client written with Python's standard library.

Supports:
    GET / POST requests
    -H / --header   add a request header (repeatable)
    -d / --data     send request body data (implies POST)
    -o / --output   write the response body to a file
    -I / --head     send a HEAD request and show only response headers
    -v / --verbose  show request/response headers on stderr

Examples:
    python3 mycurl.py https://example.com
    python3 mycurl.py -I https://example.com
    python3 mycurl.py -v https://example.com
    python3 mycurl.py -X POST -H "Content-Type: application/json" \\
        -d '{"name": "test"}' https://httpbin.org/post
    python3 mycurl.py -o page.html https://example.com

Only the Python standard library (urllib) is used; no external packages.
"""

import argparse
import sys
import urllib.error
import urllib.request


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="mycurl",
        description="A small curl-like HTTP client (Python standard library only).",
    )
    parser.add_argument("url", help="URL to fetch, e.g. https://example.com")
    parser.add_argument(
        "-X", "--request",
        dest="method",
        metavar="METHOD",
        default=None,
        help="HTTP method to use, e.g. GET or POST "
             "(default: POST if -d is given, otherwise GET; HEAD if -I is given)",
    )
    parser.add_argument(
        "-H", "--header",
        dest="headers",
        action="append",
        default=[],
        metavar='"Key: Value"',
        help="add a request header; may be repeated",
    )
    parser.add_argument(
        "-d", "--data",
        dest="data",
        action="append",
        default=None,
        metavar="DATA",
        help="data to send in the request body (implies POST). "
             "May be repeated; pieces are joined with '&'. "
             "Use @filename to read data from a file.",
    )
    parser.add_argument(
        "-o", "--output",
        dest="output",
        metavar="FILE",
        default=None,
        help="write the response body to FILE instead of stdout",
    )
    parser.add_argument(
        "-I", "--head",
        dest="head",
        action="store_true",
        help="send a HEAD request and show only the response headers",
    )
    parser.add_argument(
        "-i", "--include",
        dest="include",
        action="store_true",
        help="include the response headers in the output",
    )
    parser.add_argument(
        "-v", "--verbose",
        dest="verbose",
        action="store_true",
        help="verbose mode: print request and response headers to stderr",
    )
    return parser.parse_args(argv)


def parse_headers(header_args):
    """Turn ['Key: Value', ...] into a dict. Raises ValueError on bad input."""
    headers = {}
    for item in header_args:
        if ":" not in item:
            raise ValueError(
                'invalid header %r: expected "Key: Value"' % item
            )
        key, value = item.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError("invalid header %r: empty header name" % item)
        headers[key] = value
    return headers


def build_body(data_args):
    """Join -d pieces into bytes, reading @file pieces from disk."""
    if data_args is None:
        return None
    pieces = []
    for item in data_args:
        if item.startswith("@"):
            with open(item[1:], "rb") as fh:
                pieces.append(fh.read())
        else:
            pieces.append(item.encode("utf-8"))
    return b"&".join(pieces)


def has_header(headers, name):
    return any(key.lower() == name.lower() for key in headers)


def print_verbose_request(method, url, headers, body):
    print("> %s %s" % (method, url), file=sys.stderr)
    for key, value in headers.items():
        print("> %s: %s" % (key, value), file=sys.stderr)
    if body is not None:
        print("> Content-Length: %d" % len(body), file=sys.stderr)
    print(">", file=sys.stderr)


def print_verbose_response(status, reason, response_headers):
    print("< HTTP %s %s" % (status, reason or ""), file=sys.stderr)
    for key, value in response_headers:
        print("< %s: %s" % (key, value), file=sys.stderr)
    print("<", file=sys.stderr)


def format_header_block(status, reason, response_headers):
    lines = ["HTTP %s %s" % (status, reason or "")]
    lines += ["%s: %s" % (key, value) for key, value in response_headers]
    return "\r\n".join(lines) + "\r\n\r\n"


def main(argv=None):
    args = parse_args(argv)

    try:
        headers = parse_headers(args.headers)
        body = build_body(args.data)
    except (ValueError, OSError) as exc:
        print("mycurl: %s" % exc, file=sys.stderr)
        return 2

    # Decide the method, following curl's conventions:
    # -I means HEAD, -d implies POST, otherwise GET. -X overrides all.
    if args.method:
        method = args.method.upper()
    elif args.head:
        method = "HEAD"
    elif body is not None:
        method = "POST"
    else:
        method = "GET"

    if not has_header(headers, "User-Agent"):
        headers["User-Agent"] = "mycurl/1.0"
    # Like curl, -d defaults to form-encoded data unless told otherwise.
    if body is not None and not has_header(headers, "Content-Type"):
        headers["Content-Type"] = "application/x-www-form-urlencoded"

    request = urllib.request.Request(
        args.url, data=body, headers=headers, method=method
    )

    if args.verbose:
        print_verbose_request(method, args.url, headers, body)

    try:
        with urllib.request.urlopen(request) as response:
            status = response.status
            reason = response.reason
            response_headers = list(response.headers.items())
            response_body = response.read()
    except urllib.error.HTTPError as exc:
        # An HTTP error status (4xx/5xx) is still a response: like curl
        # without --fail, show its headers/body instead of crashing.
        status = exc.code
        reason = exc.reason
        response_headers = list(exc.headers.items()) if exc.headers else []
        response_body = exc.read() if exc.fp is not None else b""
    except urllib.error.URLError as exc:
        print("mycurl: could not fetch %s: %s" % (args.url, exc.reason),
              file=sys.stderr)
        return 1
    except ValueError as exc:
        # e.g. a URL without a scheme such as "example.com"
        print("mycurl: %s" % exc, file=sys.stderr)
        return 2

    if args.verbose:
        print_verbose_response(status, reason, response_headers)

    # Assemble what goes to stdout / the output file.
    if args.head:
        output = format_header_block(status, reason, response_headers).encode(
            "utf-8", "replace"
        )
    elif args.include:
        output = format_header_block(
            status, reason, response_headers
        ).encode("utf-8", "replace") + response_body
    else:
        output = response_body

    if args.output:
        try:
            with open(args.output, "wb") as fh:
                fh.write(output)
        except OSError as exc:
            print("mycurl: cannot write to %s: %s" % (args.output, exc),
                  file=sys.stderr)
            return 1
        if args.verbose:
            print("* wrote %d bytes to %s" % (len(output), args.output),
                  file=sys.stderr)
    else:
        sys.stdout.buffer.write(output)
        sys.stdout.buffer.flush()

    return 0


if __name__ == "__main__":
    sys.exit(main())
