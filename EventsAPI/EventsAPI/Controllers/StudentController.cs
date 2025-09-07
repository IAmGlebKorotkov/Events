using EventsAPI.DTOs.Events;
using EventsAPI.Services;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize]
    public class StudentsController : ControllerBase
    {
        private readonly IStudentService _studentService;

        public StudentsController(IStudentService studentService)
        {
            _studentService = studentService;
        }

        [HttpGet("events")]
        public async Task<IActionResult> GetAllEvents()
        {
            try
            {
                var studentEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(studentEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var events = await _studentService.GetAllEventsAsync(studentEmail);
                return Ok(events);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("events/{eventId}/register")]
        public async Task<IActionResult> RegisterForEvent(Guid eventId)
        {
            try
            {
                var studentEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(studentEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                await _studentService.RegisterForEventAsync(eventId, studentEmail);
                return Ok(new { message = "Успешная регистрация на событие" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpDelete("events/{eventId}/register")]
        public async Task<IActionResult> CancelRegistration(Guid eventId)
        {
            try
            {
                var studentEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(studentEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                await _studentService.CancelRegistrationAsync(eventId, studentEmail);
                return Ok(new { message = "Регистрация отменена" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet("events/registered")]
        public async Task<IActionResult> GetRegisteredEvents()
        {
            try
            {
                var studentEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(studentEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var events = await _studentService.GetRegisteredEventsAsync(studentEmail);
                return Ok(events);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet("events/available")]
        public async Task<IActionResult> GetAvailableEvents()
        {
            try
            {
                var studentEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(studentEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var events = await _studentService.GetAvailableEventsAsync(studentEmail);
                return Ok(events);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
    }
}