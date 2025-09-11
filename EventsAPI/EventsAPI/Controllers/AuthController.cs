using EventsAPI.DTOs.Auth;
using EventsAPI.Services;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class AuthController : ControllerBase
    {
        private readonly IAuthService _authService;
        private readonly JwtService _jwtService;

        public AuthController(IAuthService authService, JwtService jwtService)
        {
            _authService = authService;
            _jwtService = jwtService;
        }

        [HttpPost("login")]
        [AllowAnonymous]
        public async Task<IActionResult> Login([FromBody] LoginDto loginDto)
        {
            try
            {
                var result = await _authService.LoginAsync(loginDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("register")]
        [AllowAnonymous]
        public async Task<IActionResult> Register([FromBody] RegisterDto registerDto)
        {
            try
            {
                var result = await _authService.RegisterAsync(registerDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
        
        [HttpGet("profile")]
        [Authorize]
        public async Task<IActionResult> GetProfile()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                Console.WriteLine($"Email from token: {userEmail}");
        
                if (string.IsNullOrEmpty(userEmail))
                {
                    return BadRequest(new { 
                        message = "Email not found in token",
                        isAuthenticated = HttpContext.User?.Identity?.IsAuthenticated
                    });
                }

                var userProfile = await _authService.GetProfileAsync(userEmail);
                return Ok(userProfile);
            }
            catch (Exception ex)
            {
                return BadRequest(new { 
                    message = ex.Message,
                    email = JwtService.GetEmailFromClaims(HttpContext)
                });
            }
        }

        [HttpPut("profile")]
        [Authorize]
        public async Task<IActionResult> UpdateProfile([FromBody] UpdateProfileDto updateProfileDto)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                var result = await _authService.UpdateProfileAsync(userEmail, updateProfileDto);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
        
        [HttpPost("logout")]
        [Authorize]
        public async Task<IActionResult> Logout()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                // Автоматически получаем токен из заголовка Authorization
                var token = HttpContext.Request.Headers["Authorization"].FirstOrDefault()?.Split(" ").Last();
        
                if (string.IsNullOrEmpty(token))
                {
                    return BadRequest(new { message = "Authorization header is missing" });
                }

                var result = await _authService.LogoutAsync(token);
        
                if (result)
                {
                    return Ok(new { message = "Successfully logged out" });
                }
                else
                {
                    return BadRequest(new { message = "Logout failed" });
                }
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
    }
}