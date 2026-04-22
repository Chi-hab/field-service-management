import { describe, expect, it } from "vitest";

import { tokenStore } from "@/lib/auth";

describe("tokenStore", () => {
  it("round-trips access and refresh tokens", () => {
    tokenStore.set("a", "r");
    expect(tokenStore.getAccess()).toBe("a");
    expect(tokenStore.getRefresh()).toBe("r");
    tokenStore.clear();
    expect(tokenStore.getAccess()).toBeNull();
    expect(tokenStore.getRefresh()).toBeNull();
  });
});
